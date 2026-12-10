package kz.knowledgeacademy.learning;

import kz.knowledgeacademy.bank.QuestionBank;
import java.time.*;
import java.util.*;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/** Derived projections: retries, page refreshes and transfer submissions cannot mint duplicate XP. */
@Service
public class LearningProgress {
    public static final ZoneId LEARNING_ZONE=ZoneId.of("Asia/Almaty");
    public record Event(String bank,String question,int number,boolean correct,boolean first,Integer assistance,Instant at){
        boolean independent(){return assistance!=null&&assistance==0;}
    }
    public record Review(String bank,String bankTitle,String question,int number,int stage,Instant last,Instant due){}
    public record Rewards(long xp,long level,int levelXp,int firstCorrect,int recovered,int today,int goal){
        public boolean firstBadge(){return firstCorrect+recovered>=1;}
        public boolean recoveryBadge(){return recovered>=1;}
        public boolean tenBadge(){return firstCorrect+recovered>=10;}
        public boolean missionComplete(){return today>=goal;}
    }
    private final AttemptRepository attempts;
    private final LearnerRepository learners;
    private final QuestionBank banks;
    public LearningProgress(AttemptRepository attempts,LearnerRepository learners,QuestionBank banks){
        this.attempts=attempts;this.learners=learners;this.banks=banks;
    }
    private List<Event> events(UUID learner){
        return attempts.findProjectedByLearnerIdOrderBySubmittedAtAscIdAsc(learner).stream().map(a->new Event(a.getBankId(),a.getQuestionId(),a.getQuestionNumber(),a.isCorrect(),a.isFirstAttempt(),a.getAssistance(),a.getSubmittedAt())).toList();
    }
    public static List<Review> schedule(List<Event> events,Map<String,String> titles,Instant now){
        Map<String,Review> states=new HashMap<>();
        for(var e:events){
            if(e.at()==null||e.at().isAfter(now)||e.assistance()==null||e.assistance()<0||e.assistance()>3)continue;
            var prior=states.get(e.question());
            if(prior!=null&&e.at().isBefore(prior.last()))continue;
            boolean independent=e.correct()&&e.independent();
            if(independent&&prior!=null&&prior.stage()>0&&e.at().isBefore(prior.due()))continue;
            int stage=independent?(prior==null?1:Math.min(3,prior.stage()+1)):0;
            int days=switch(stage){case 2->3;case 3->7;default->1;};
            states.put(e.question(),new Review(e.bank(),titles.getOrDefault(e.bank(),e.bank()),e.question(),e.number(),stage,e.at(),e.at().plus(Duration.ofDays(days))));
        }
        return states.values().stream().sorted(Comparator.comparing(Review::due).thenComparing(Review::question)).toList();
    }
    public static Rewards rewards(List<Event> events,Instant now,int goal){
        Map<String,Boolean> first=new HashMap<>();Set<String> recovered=new HashSet<>(),today=new HashSet<>();
        var day=LocalDate.ofInstant(now,LEARNING_ZONE);
        for(var e:events){
            if(e.at()==null||e.at().isAfter(now))continue;
            if(e.first())first.putIfAbsent(e.question(),e.correct());
            else if(e.correct()&&Boolean.FALSE.equals(first.get(e.question())))recovered.add(e.question());
            if(LocalDate.ofInstant(e.at(),LEARNING_ZONE).equals(day))today.add(e.question());
        }
        int correct=(int)first.values().stream().filter(Boolean::booleanValue).count();
        long xp=10L*correct+5L*recovered.size();
        return new Rewards(xp,1+xp/50,(int)(xp%50),correct,recovered.size(),today.size(),goal);
    }
    @Transactional(readOnly=true)
    public Rewards rewards(UUID learner){
        int goal=learners.findById(learner).orElseThrow().getMissionGoal();
        return rewards(events(learner),Instant.now(),goal);
    }
    @Transactional(readOnly=true)
    public List<Review> queue(UUID learner){
        Map<String,String> titles=new HashMap<>();Map<String,QuestionBank.SkillItem> items=new HashMap<>();Map<String,String> owners=new HashMap<>();
        for(var b:banks.banks()){
            titles.put(b.id(),b.title());
            for(var item:banks.skillItems(b.id())){items.put(item.id(),item);owners.put(item.id(),b.id());}
        }
        var now=Instant.now();
        return schedule(events(learner),titles,now).stream()
            .filter(r->!r.due().isAfter(now)&&items.containsKey(r.question())&&r.bank().equals(owners.get(r.question()))&&r.number()==items.get(r.question()).number()).toList();
    }
    @Transactional
    public void goal(UUID learner,int goal){
        if(!Set.of(5,10,15).contains(goal))throw new IllegalArgumentException();
        learners.lockById(learner).orElseThrow().setMissionGoal(goal);
    }
}
