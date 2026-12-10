package kz.knowledgeacademy.learning;

import kz.knowledgeacademy.bank.QuestionBank;
import java.util.*;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class TutorService {
    private final LearnerRepository profiles;
    private final HintRepository hints;
    private final AttemptRepository attempts;
    private final QuestionBank bank;
    private final MasteryService mastery;
    public TutorService(LearnerRepository profiles,HintRepository hints,AttemptRepository attempts,QuestionBank bank,MasteryService mastery){
        this.profiles=profiles;this.hints=hints;this.attempts=attempts;this.bank=bank;this.mastery=mastery;
    }
    public record Hint(int depth,String text){}
    public record Guided(int depth,kz.knowledgeacademy.bank.ExtraLesson lesson){}
    @Transactional
    public Guided solution(UUID learner,String bankId,int number,String lang){
        profiles.lockById(learner).orElseThrow();
        var q=bank.question(bankId,number,lang);
        var lesson=bank.extra(bankId,number,lang,learner.toString()).orElseThrow();
        var state=hints.findByLearnerIdAndQuestionId(learner,q.id()).orElseGet(()->new PendingHint(learner,q.id(),4));
        state.mark(4);hints.save(state);
        // Memory and recall are post-answer teaching material, not part of H4.
        var guidedLesson=new kz.knowledgeacademy.bank.ExtraLesson(lesson.concept(),lesson.steps(),lesson.check(),lesson.trap(),lesson.alternative(),lesson.options(),lesson.transferPrompt(),lesson.graphJson(),lesson.triangleJson(),lesson.traceJson(),"","");
        return new Guided(4,guidedLesson);
    }
    public record Recommendation(int number,String kind){}
    private static String loc(String lang,String ru,String kk,String en){return switch(lang){case "kk"->kk;case "en"->en;default->ru;};}
    @Transactional(readOnly=true)
    public String mode(UUID learner){return profiles.findById(learner).orElseThrow().getTutorMode();}
    @Transactional
    public void changeMode(UUID learner,String mode){
        if(!Set.of("standard","junior","senior").contains(mode))throw new IllegalArgumentException();
        profiles.lockById(learner).orElseThrow().setTutorMode(mode);
    }
    @Transactional
    public Hint hint(UUID learner,String bankId,int number,String lang,int depth){
        if(depth<1||depth>3)throw new IllegalArgumentException();
        var profile=profiles.lockById(learner).orElseThrow();
        var q=bank.question(bankId,number,lang);
        var pending=hints.findByLearnerIdAndQuestionId(learner,q.id());
        int previous=pending.map(PendingHint::getDepth).orElse(0);
        if(depth>previous+1)throw new IllegalArgumentException();
        var state=pending.orElseGet(()->new PendingHint(learner,q.id(),depth));
        state.mark(depth);hints.save(state);
        String fallback=prompt(bankId,q.hint(),lang,profile.getTutorMode(),depth);
        String text=bank.progressiveHint(bankId,number,lang,depth).map(authored->fallback+"\n"+authored).orElse(fallback);
        return new Hint(depth,text);
    }
    @Transactional(readOnly=true)
    public int depth(UUID learner,String questionId){return hints.findByLearnerIdAndQuestionId(learner,questionId).map(PendingHint::getDepth).orElse(0);}
    static String prompt(String bankId,String authored,String lang,String mode,int depth){
        if(depth==1)return switch(mode){
            case "junior"->loc(lang,"Запиши данные отдельно. Что нужно найти? Нарисуй схему.","Берілгендерді жаз. Нені табу керек? Сызба сал.","List the givens. What must you find? Draw a sketch.");
            case "senior"->loc(lang,"Сформулируй искомое, данные и ограничения.","Ізделетін шаманы, деректер мен шектеулерді тұжырымда.","State the target, givens and constraints.");
            default->loc(lang,"Что известно и что нужно найти?","Не белгілі және нені табу керек?","What is given and what must you find?");
        };
        if(depth==2){
            if(!authored.isBlank())return loc(lang,"Авторская подсказка: ","Авторлық көмек: ","Authored hint: ")+authored;
            if("cs".equals(bankId))return loc(lang,"Общая стратегия: проследи каждую операцию.","Жалпы тәсіл: әр амалды ретімен орында.","General strategy: trace each operation.");
            if(Set.of("ef","rw","de").contains(bankId))return loc(lang,"Общая стратегия: найди правило или доказательство в тексте.","Жалпы тәсіл: мәтіннен ереже не дәлел тап.","General strategy: find the rule or evidence in the text.");
            return loc(lang,"Общая стратегия: выбери подходящее правило.","Жалпы тәсіл: сәйкес ережені таңда.","General strategy: choose the applicable rule.");
        }
        return switch(mode){
            case "junior"->loc(lang,"Проверь числа, знаки и единицы на простом примере.","Сандарды, таңбаларды және өлшемдерді мысалмен тексер.","Check numbers, signs and units with a simple example.");
            case "senior"->loc(lang,"Проверь независимым методом или контрпримером.","Тәуелсіз әдіспен не қарсы мысалмен тексер.","Verify with an independent method or counterexample.");
            default->loc(lang,"Можно ли обосновать каждый шаг?","Әр қадамды негіздей аласың ба?","Can you justify each step?");
        };
    }
    public String error(String bankId,int number,String lang,String answer,boolean correct){
        if(correct)return "";
        var rationale=bank.choiceRationale(bankId,number,lang,answer);
        return rationale.orElse(loc(lang,"По одному ответу точную причину ошибки установить нельзя. Проверь промежуточные шаги.","Бір жауаптан қатенің нақты себебін анықтау мүмкін емес. Аралық қадамдарды тексер.","The exact cause cannot be inferred from one answer. Check intermediate steps."));
    }
    @Transactional(readOnly=true)
    public Optional<Recommendation> recommend(UUID learner,String bankId,int number){
        var items=bank.skillItems(bankId);var current=items.get(number-1);
        Map<String,LearningAttempt> latest=new HashMap<>();
        for(var a:attempts.findByLearnerIdAndBankIdOrderBySubmittedAtDescIdDesc(learner,bankId))latest.putIfAbsent(a.getQuestionId(),a);
        for(int phase=0;phase<4;phase++)for(var q:items){
            if(q.number()==number)continue;
            var a=latest.get(q.id());boolean same=q.skill().equals(current.skill()),missing=a==null,wrong=a!=null&&!a.isCorrect();
            if((phase==0&&same&&wrong)||(phase==1&&same&&missing)||(phase==2&&wrong)||(phase==3&&missing)){
                if(phase==1){var chosen=mastery.adaptive(learner,bankId,number);if(chosen.isPresent())return Optional.of(new Recommendation(chosen.get(),"adaptive"));}
                return Optional.of(new Recommendation(q.number(),wrong?"review":same?"related":"new"));
            }
        }
        return Optional.empty();
    }
}
