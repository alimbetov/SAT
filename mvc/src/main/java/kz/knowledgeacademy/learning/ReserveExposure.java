package kz.knowledgeacademy.learning;
import jakarta.persistence.*;
import java.time.Instant;
import java.util.UUID;
@Entity
@Table(name="reserve_exposure")
public class ReserveExposure {
 @Id private UUID id;
 @Column(name="learner_id",nullable=false) private UUID learnerId;
 @Column(name="reserve_id",nullable=false,length=64) private String reserveId;
 @Column(name="issued_at",nullable=false) private Instant issuedAt;
 @Column(length=2000) private String answer;
 @Column private Boolean correct;
 @Column(name="submitted_at") private Instant submittedAt;
 protected ReserveExposure(){}
 ReserveExposure(UUID learner,String reserve){id=UUID.randomUUID();learnerId=learner;reserveId=reserve;issuedAt=Instant.now();}
 void submit(String answer,boolean correct){this.answer=answer;this.correct=correct;submittedAt=Instant.now();}
 public UUID getId(){return id;}
 public String getReserveId(){return reserveId;}
 public String getAnswer(){return answer;}
 public Boolean getCorrect(){return correct;}
}
