package kz.knowledgeacademy.learning;

import jakarta.persistence.*;
import java.time.Instant;
import java.util.UUID;

@Entity
@Table(name="transfer_attempt")
public class TransferAttempt {
    @Id private UUID id;
    @Column(name="parent_attempt_id",nullable=false,unique=true) private UUID parentAttemptId;
    @Column(nullable=false,length=2000) private String answer;
    @Column(nullable=false) private boolean correct;
    @Column(name="submitted_at",nullable=false) private Instant submittedAt;
    protected TransferAttempt(){}
    TransferAttempt(UUID parent,String answer,boolean correct){
        this.id=UUID.randomUUID();this.parentAttemptId=parent;this.answer=answer;this.correct=correct;this.submittedAt=Instant.now();
    }
    public String getAnswer(){return answer;}
    public boolean isCorrect(){return correct;}
}
