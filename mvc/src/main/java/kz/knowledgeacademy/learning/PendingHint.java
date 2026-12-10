package kz.knowledgeacademy.learning;
import jakarta.persistence.*;
import java.util.UUID;
@Entity
@Table(name="tutor_pending_hint")
public class PendingHint {
    @Id private UUID id;
    @Column(name="learner_id",nullable=false) private UUID learnerId;
    @Column(name="question_id",nullable=false,length=160) private String questionId;
    @Column(nullable=false) private int depth;
    protected PendingHint(){}
    PendingHint(UUID learner,String question,int depth){id=UUID.randomUUID();learnerId=learner;questionId=question;this.depth=depth;}
    void mark(int value){depth=Math.max(depth,value);}
    public int getDepth(){return depth;}
}
