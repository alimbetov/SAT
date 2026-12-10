package kz.knowledgeacademy.learning;

import kz.knowledgeacademy.bank.QuestionBank;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import java.util.*;

@Service
public class LearningHistory {
    public record Summary(long attempts,long uniqueQuestions,long firstCorrect) {}
    private final LearnerRepository profiles;
    private final AttemptRepository attempts;
    private final QuestionBank bank;
    private final HintRepository hints;
    public LearningHistory(LearnerRepository profiles,AttemptRepository attempts,QuestionBank bank,HintRepository hints){
        this.profiles=profiles; this.attempts=attempts; this.bank=bank;this.hints=hints;
    }
    @Transactional
    public UUID createProfile(String hash){return profiles.save(new LearnerProfile(hash)).getId();}
    @Transactional(readOnly=true)
    public Optional<UUID> resolve(String hash){return profiles.findByTokenHash(hash).map(LearnerProfile::getId);}
    @Transactional
    public LearningAttempt submit(UUID learner,UUID submission,String bankId,int number,String lang,String answer){
        profiles.lockById(learner).orElseThrow();
        var question=bank.question(bankId,number,lang);
        var previous=attempts.findByLearnerIdAndSubmissionId(learner,submission);
        if(previous.isPresent()){
            var a=previous.get();
            if(!a.getBankId().equals(bankId)||!a.getQuestionId().equals(question.id())||a.getQuestionNumber()!=number||!a.getAnswer().equals(answer)) throw new SubmissionConflict();
            return a;
        }
        var result=bank.check(bankId,number,lang,answer);
        boolean first=!attempts.existsByLearnerIdAndQuestionId(learner,question.id());
        var pending=hints.findByLearnerIdAndQuestionId(learner,question.id());
        int depth=pending.map(PendingHint::getDepth).orElse(0);
        pending.ifPresent(hints::delete);
        return attempts.save(new LearningAttempt(learner,submission,bankId,question.id(),number,answer,result.correct(),first,depth));
    }
    @Transactional(readOnly=true)
    public Optional<LearningAttempt> result(UUID learner,UUID id){return attempts.findByIdAndLearnerId(id,learner);}
    @Transactional(readOnly=true)
    public Summary summary(UUID learner){return new Summary(attempts.countByLearnerId(learner),attempts.countByLearnerIdAndFirstAttemptTrue(learner),attempts.countByLearnerIdAndFirstAttemptTrueAndCorrectTrue(learner));}
    @Transactional(readOnly=true)
    public List<LearningAttempt> recent(UUID learner){return attempts.findTop20ByLearnerIdOrderBySubmittedAtDescIdDesc(learner);}
    public static final class SubmissionConflict extends RuntimeException {}
}
