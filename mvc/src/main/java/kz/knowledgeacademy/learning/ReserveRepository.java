package kz.knowledgeacademy.learning;
import java.util.*;
import org.springframework.data.jpa.repository.JpaRepository;
public interface ReserveRepository extends JpaRepository<ReserveExposure,UUID>{
 List<ReserveExposure> findByLearnerIdOrderByIssuedAtAsc(UUID learnerId);
 Optional<ReserveExposure> findByIdAndLearnerId(UUID id,UUID learnerId);
}
