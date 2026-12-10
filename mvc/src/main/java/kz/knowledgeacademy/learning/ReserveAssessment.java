package kz.knowledgeacademy.learning;
import java.util.*;
import kz.knowledgeacademy.bank.ReserveBank;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
@Service
public class ReserveAssessment {
 private final LearnerRepository learners;private final ReserveRepository exposures;private final ReserveBank bank;
 public ReserveAssessment(LearnerRepository learners,ReserveRepository exposures,ReserveBank bank){this.learners=learners;this.exposures=exposures;this.bank=bank;}
 public record View(UUID id,ReserveBank.Prompt prompt,ReserveBank.Result result){}
 public record Summary(long issued,long answered,long correct){}
 @Transactional
 public Optional<UUID> issue(UUID learner,String subject){
  if(!Set.of("math","cs").contains(subject))throw new IllegalArgumentException();
  learners.lockById(learner).orElseThrow();
  var ids=bank.ids(subject);var existing=exposures.findByLearnerIdOrderByIssuedAtAsc(learner);
  var pending=existing.stream().filter(x->ids.contains(x.getReserveId())&&x.getCorrect()==null).findFirst();
  if(pending.isPresent())return Optional.of(pending.get().getId());
  var used=new HashSet<String>();existing.forEach(x->used.add(x.getReserveId()));
  return ids.stream().filter(id->!used.contains(id)).findFirst().map(id->exposures.save(new ReserveExposure(learner,id)).getId());
 }
 @Transactional(readOnly=true)
 public View view(UUID learner,UUID id,String lang){
  var e=exposures.findByIdAndLearnerId(id,learner).orElseThrow();
  var r=e.getCorrect()==null?null:bank.check(e.getReserveId(),e.getAnswer());
  return new View(id,bank.prompt(e.getReserveId(),lang),r);
 }
 @Transactional
 public void submit(UUID learner,UUID id,String answer){
  learners.lockById(learner).orElseThrow();
  var e=exposures.findByIdAndLearnerId(id,learner).orElseThrow();
  if(e.getCorrect()!=null){if(!e.getAnswer().equals(answer))throw new LearningHistory.SubmissionConflict();return;}
  e.submit(answer,bank.check(e.getReserveId(),answer).correct());
 }
 @Transactional(readOnly=true)
 public Summary summary(UUID learner,String subject){
  var ids=bank.ids(subject);var all=exposures.findByLearnerIdOrderByIssuedAtAsc(learner).stream().filter(e->ids.contains(e.getReserveId())).toList();
  return new Summary(all.size(),all.stream().filter(e->e.getCorrect()!=null).count(),all.stream().filter(e->Boolean.TRUE.equals(e.getCorrect())).count());
 }
}
