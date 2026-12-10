package kz.knowledgeacademy.learning;

import kz.knowledgeacademy.bank.QuestionBank;
import java.time.Instant;
import java.util.*;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class MasteryService {
    public record Event(String bank,String question,int number,boolean correct,boolean first,Integer assistance,Instant at) {
        public boolean known(){return assistance!=null&&assistance>=0&&assistance<=4;}
        public boolean independent(){return known()&&assistance==0;}
    }
    public record Evidence(int attempted,int independent,int correct,int assisted,int unknown) {
        public String status(){return independent<3?"insufficient":correct*5L>=independent*4L?"progress":"practice";}
        public int percent(){return independent==0?0:(int)Math.round(100.0*correct/independent);}
    }
    public record SkillRow(String bank,String bankTitle,String skill,int total,int nextNumber,Evidence evidence){}
    public record Rank(String scale,int value){}
    private final AttemptRepository attempts;
    private final QuestionBank bank;
    public MasteryService(AttemptRepository attempts,QuestionBank bank){this.attempts=attempts;this.bank=bank;}
    private static Event event(AttemptRepository.Evidence a){return new Event(a.getBankId(),a.getQuestionId(),a.getQuestionNumber(),a.isCorrect(),a.isFirstAttempt(),a.getAssistance(),a.getSubmittedAt());}
    // Registered exact duplicate clusters only. This is not a semantic skill merge.
    // Keep historical IDs; treat repeated exposure to the same exact task as one.
    private static final Map<String,String> EXACT_TASK_ALIASES=Map.of(
        "PV2-DR-ADV-absolute_value-2-02","PV2-DR-ADV-absolute_value-1-10",
        "PV2-MIX-ALG-16","PV2-DR-ALG-linear_inequalities-1-06");
    private static String exposureKey(String id){return EXACT_TASK_ALIASES.getOrDefault(id,id);}
    private static Set<String> exposed(List<Event> events){
        Set<String> keys=new HashSet<>();
        for(var e:events)keys.add(exposureKey(e.question()));
        return keys;
    }
    public static Evidence summarize(Collection<String> ids,List<Event> events){
        Set<String> allowed=new HashSet<>(ids),seen=new HashSet<>();
        Set<String> relevantKeys=new HashSet<>();for(String id:ids)relevantKeys.add(exposureKey(id));
        int attempted=0,independent=0,correct=0,assisted=0,unknown=0;
        // Events are chronological (submittedAt, id). An exposure outside this raw
        // group blocks duplicate credit, but never grants cross-bank mastery.
        for(var e:events){
            String key=exposureKey(e.question());
            if(!relevantKeys.contains(key)||!seen.add(key))continue;
            if(!e.first()||!allowed.contains(e.question()))continue;
            attempted++;
            if(!e.known())unknown++;
            else if(!e.independent())assisted++;
            else {independent++;if(e.correct())correct++;}
        }
        return new Evidence(attempted,independent,correct,assisted,unknown);
    }
    public static Optional<Rank> rank(String difficulty){
        if(difficulty==null)return Optional.empty();
        if(difficulty.matches("L[1-5]"))return Optional.of(new Rank("L",Integer.parseInt(difficulty.substring(1))));
        return switch(difficulty){
            case "Easy"->Optional.of(new Rank("drill",1));
            case "Medium"->Optional.of(new Rank("drill",2));
            case "Hard"->Optional.of(new Rank("drill",3));
            case "750–800"->Optional.of(new Rank("drill",4));
            default->Optional.empty();
        };
    }
    public static Optional<Integer> adaptive(List<QuestionBank.SkillItem> items,int number,List<Event> events){
        var current=items.stream().filter(x->x.number()==number).findFirst().orElseThrow();
        var same=items.stream().filter(x->x.skill().equals(current.skill())).toList();
        var evidence=summarize(same.stream().map(QuestionBank.SkillItem::id).toList(),events);
        var rank=rank(current.difficulty());
        if(evidence.independent()<3||rank.isEmpty())return Optional.empty();
        int goal=rank.get().value()+(evidence.correct()*5L>=evidence.independent()*4L?1:evidence.correct()*2L<evidence.independent()?-1:0);
        Set<String> tried=exposed(events);
        return same.stream().filter(q->q.number()!=number&&!tried.contains(exposureKey(q.id())))
            .filter(q->rank(q.difficulty()).filter(r->r.scale().equals(rank.get().scale())).isPresent())
            .min(Comparator.comparingInt((QuestionBank.SkillItem q)->Math.abs(rank(q.difficulty()).orElseThrow().value()-goal))
                .thenComparingInt(q->rank(q.difficulty()).orElseThrow().value()).thenComparingInt(QuestionBank.SkillItem::number))
            .map(QuestionBank.SkillItem::number);
    }
    @Transactional(readOnly=true)
    public Optional<Integer> adaptive(UUID learner,String bankId,int number){
        return adaptive(bank.skillItems(bankId),number,attempts.findProjectedByLearnerIdOrderBySubmittedAtAscIdAsc(learner).stream().map(MasteryService::event).toList());
    }
    @Transactional(readOnly=true)
    public List<SkillRow> map(UUID learner){
        var all=attempts.findProjectedByLearnerIdOrderBySubmittedAtAscIdAsc(learner).stream().map(MasteryService::event).toList();
        List<SkillRow> rows=new ArrayList<>();
        for(var b:bank.banks()){
            Map<String,List<QuestionBank.SkillItem>> groups=new LinkedHashMap<>();
            for(var item:bank.skillItems(b.id()))groups.computeIfAbsent(item.skill(),k->new ArrayList<>()).add(item);
            var events=all;
            Set<String> tried=exposed(events);
            groups.forEach((skill,items)->{
                int next=items.stream().filter(q->!tried.contains(exposureKey(q.id()))).findFirst().orElse(items.getFirst()).number();
                rows.add(new SkillRow(b.id(),b.title(),skill,items.size(),next,summarize(items.stream().map(QuestionBank.SkillItem::id).toList(),events)));
            });
        }
        return List.copyOf(rows);
    }
}
