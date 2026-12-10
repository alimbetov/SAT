package kz.knowledgeacademy.learning;

import jakarta.persistence.LockModeType;
import java.util.Optional;
import java.util.UUID;
import org.springframework.data.jpa.repository.*;
import org.springframework.data.repository.query.Param;

public interface LearnerRepository extends JpaRepository<LearnerProfile,UUID> {
    Optional<LearnerProfile> findByTokenHash(String tokenHash);
    @Lock(LockModeType.PESSIMISTIC_WRITE)
    @Query("select p from LearnerProfile p where p.id = :id")
    Optional<LearnerProfile> lockById(@Param("id") UUID id);
}
