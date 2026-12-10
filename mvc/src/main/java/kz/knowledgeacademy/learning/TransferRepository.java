package kz.knowledgeacademy.learning;
import java.util.*;
import org.springframework.data.jpa.repository.JpaRepository;
public interface TransferRepository extends JpaRepository<TransferAttempt,UUID>{
    Optional<TransferAttempt> findByParentAttemptId(UUID parentAttemptId);
}
