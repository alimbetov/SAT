package kz.knowledgeacademy.learning;

import jakarta.persistence.*;
import java.time.Instant;
import java.util.UUID;

@Entity
@Table(name="learner_profile")
public class LearnerProfile {
    @Id private UUID id;
    @Column(name="token_hash",nullable=false,unique=true,length=64) private String tokenHash;
    @Column(name="created_at",nullable=false) private Instant createdAt;
    @Column(name="tutor_mode",nullable=false,length=16) private String tutorMode="standard";
    @Column(name="mission_goal",nullable=false) private int missionGoal=5;
    protected LearnerProfile() {}
    LearnerProfile(String hash) { id=UUID.randomUUID(); tokenHash=hash; createdAt=Instant.now(); }
    public UUID getId() { return id; }
    public int getMissionGoal(){return missionGoal;}
    void setMissionGoal(int goal){missionGoal=goal;}
    public String getTutorMode(){return tutorMode;}
    void setTutorMode(String mode){tutorMode=mode;}
}
