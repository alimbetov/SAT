package kz.knowledgeacademy.learning;

import kz.knowledgeacademy.bank.QuestionBank;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import java.util.*;

@Service
public class TransferService {
    private final LearnerRepository profiles;
    private final AttemptRepository attempts;
    private final TransferRepository transfers;
    private final QuestionBank bank;
    public TransferService(LearnerRepository profiles,AttemptRepository attempts,TransferRepository transfers,QuestionBank bank){
        this.profiles=profiles;this.attempts=attempts;this.transfers=transfers;this.bank=bank;
    }
    private LearningAttempt parent(UUID learner,UUID parent,String bankId,int number,String lang){
        var q=bank.question(bankId,number,lang);
        return attempts.findByIdAndLearnerId(parent,learner)
            .filter(a->a.getBankId().equals(bankId)&&a.getQuestionId().equals(q.id())&&a.getQuestionNumber()==number)
            .orElseThrow();
    }
    @Transactional
    public void submit(UUID learner,UUID parentId,String bankId,int number,String lang,String answer){
        profiles.lockById(learner).orElseThrow();
        parent(learner,parentId,bankId,number,lang);
        var result=bank.checkTransfer(bankId,number,lang,answer).orElseThrow();
        var prior=transfers.findByParentAttemptId(parentId);
        if(prior.isPresent()){
            if(!prior.get().getAnswer().equals(answer))throw new LearningHistory.SubmissionConflict();
            return;
        }
        transfers.save(new TransferAttempt(parentId,answer,result.correct()));
    }
    public record View(boolean correct,String answer,String expected,String solution){}
    @Transactional(readOnly=true)
    public Optional<View> result(UUID learner,UUID parentId,String bankId,int number,String lang){
        parent(learner,parentId,bankId,number,lang);
        return transfers.findByParentAttemptId(parentId).map(a->{
            var r=bank.checkTransfer(bankId,number,lang,a.getAnswer()).orElseThrow();
            return new View(a.isCorrect(),a.getAnswer(),r.expected(),r.solution());
        });
    }
}
