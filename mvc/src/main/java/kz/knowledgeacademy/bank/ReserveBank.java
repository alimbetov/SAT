package kz.knowledgeacademy.bank;
import java.util.*;
import org.springframework.core.io.ClassPathResource;
import org.springframework.stereotype.Service;
import tools.jackson.databind.ObjectMapper;
@Service
public class ReserveBank {
 public record Item(String id,String subject,String skill,Map<String,String> stem,String answer,String solution){}
 public record Prompt(String id,String subject,String skill,String text){}
 public record Result(boolean correct,String expected,String solution){}
 private final List<Item> items;
 public ReserveBank(ObjectMapper mapper){
  try(var in=new ClassPathResource("reserve/reserve-r1.json").getInputStream()){
   var list=new ArrayList<Item>();var ids=new HashSet<String>();
   for(var q:mapper.readTree(in).path("questions")){
    var i=new Item(q.path("id").asText(),q.path("subject").asText(),q.path("skill").asText(),
       Map.of("ru",q.path("stem").path("ru").asText(),"kk",q.path("stem").path("kk").asText(),"en",q.path("stem").path("en").asText()),q.path("answer").asText(),q.path("solution").asText());
    if(!ids.add(i.id())||!Set.of("math","cs").contains(i.subject())||i.answer().isBlank()||i.stem().values().stream().anyMatch(String::isBlank))throw new IllegalStateException("Invalid reserve");
    list.add(i);
   }
   if(list.size()!=12)throw new IllegalStateException("Reserve count");items=List.copyOf(list);
  }catch(Exception e){throw new IllegalStateException("Cannot load reserve",e);}
 }
 public List<String> ids(String subject){return items.stream().filter(i->i.subject().equals(subject)).map(Item::id).toList();}
 private Item item(String id){return items.stream().filter(i->i.id().equals(id)).findFirst().orElseThrow();}
 public Prompt prompt(String id,String lang){var i=item(id);return new Prompt(id,i.subject(),i.skill(),i.stem().get(lang));}
 public Result check(String id,String answer){if(answer==null||answer.isBlank()||answer.length()>2000)throw new IllegalArgumentException();var i=item(id);return new Result(AnswerComparator.equivalent(answer,i.answer()),i.answer(),i.solution());}
}
