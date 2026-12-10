package kz.knowledgeacademy.learning;

import java.util.*;
import org.springframework.data.jpa.repository.JpaRepository;

public interface AttemptRepository extends JpaRepository<LearningAttempt,UUID> {
    Optional<LearningAttempt> findByLearnerIdAndSubmissionId(UUID learnerId,UUID submissionId);
    Optional<LearningAttempt> findByIdAndLearnerId(UUID id,UUID learnerId);
    boolean existsByLearnerIdAndQuestionId(UUID learnerId,String questionId);
    long countByLearnerId(UUID learnerId);
    long countByLearnerIdAndFirstAttemptTrue(UUID learnerId);
    long countByLearnerIdAndFirstAttemptTrueAndCorrectTrue(UUID learnerId);
    List<LearningAttempt> findByLearnerIdAndBankIdOrderBySubmittedAtDescIdDesc(UUID learnerId,String bankId);
    List<LearningAttempt> findTop20ByLearnerIdOrderBySubmittedAtDescIdDesc(UUID learnerId);
}
