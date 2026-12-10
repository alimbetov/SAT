package kz.knowledgeacademy.learning;
import java.util.*;
import org.springframework.data.jpa.repository.JpaRepository;
public interface HintRepository extends JpaRepository<PendingHint,UUID>{
    Optional<PendingHint> findByLearnerIdAndQuestionId(UUID learnerId,String questionId);
}
