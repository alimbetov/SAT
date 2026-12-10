package kz.knowledgeacademy.learning;

import jakarta.persistence.*;
import java.time.Instant;
import java.util.UUID;

@Entity
@Table(name="learning_attempt")
public class LearningAttempt {
    @Id private UUID id;
    @Column(name="learner_id",nullable=false) private UUID learnerId;
    @Column(name="submission_id",nullable=false) private UUID submissionId;
    @Column(name="bank_id",nullable=false,length=16) private String bankId;
    @Column(name="question_id",nullable=false,length=160) private String questionId;
    @Column(name="question_number",nullable=false) private int questionNumber;
    @Column(nullable=false,length=2000) private String answer;
    @Column(nullable=false) private boolean correct;
    @Column(name="first_attempt",nullable=false) private boolean firstAttempt;
    @Column(name="submitted_at",nullable=false) private Instant submittedAt;
    @Column private Integer assistance;
    protected LearningAttempt() {}
    LearningAttempt(UUID learnerId,UUID submissionId,String bankId,String questionId,int questionNumber,String answer,boolean correct,boolean firstAttempt,int assistance) {
        this.id=UUID.randomUUID(); this.learnerId=learnerId; this.submissionId=submissionId; this.bankId=bankId;
        this.questionId=questionId; this.questionNumber=questionNumber; this.answer=answer;
        this.correct=correct; this.firstAttempt=firstAttempt; this.assistance=assistance; this.submittedAt=Instant.now();
    }
    public UUID getId(){return id;}
    public Integer getAssistance(){return assistance;}
    public String getBankId(){return bankId;}
    public String getQuestionId(){return questionId;}
    public int getQuestionNumber(){return questionNumber;}
    public String getAnswer(){return answer;}
    public boolean isCorrect(){return correct;}
    public boolean isFirstAttempt(){return firstAttempt;}
    public Instant getSubmittedAt(){return submittedAt;}
}
