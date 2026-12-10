package kz.knowledgeacademy;
import org.junit.jupiter.api.Test;
import tools.jackson.databind.ObjectMapper;
import kz.knowledgeacademy.bank.*;
import java.text.Normalizer;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;
class ReserveBankTest {
 private String norm(String s){return Normalizer.normalize(s,Normalizer.Form.NFKC).toLowerCase(Locale.ROOT).replaceAll("(?U)\\s+"," ").strip();}
 @Test void reserveDistinctFromCanonicalStemsAndKeys(){
  var mapper=new ObjectMapper();var main=new QuestionBank(mapper);var reserve=new ReserveBank(mapper);
  Set<String> stems=new HashSet<>(),ids=new HashSet<>();
  for(var b:main.banks())for(int n=1;n<=b.count();n++){var q=main.question(b.id(),n,"en");stems.add(norm(q.stem()));ids.add(q.id());}
  var expected=List.of("31/45","8","248.4","-3/2","176","20","213","41","7","3","4","10");
  var all=new ArrayList<String>();all.addAll(reserve.ids("math"));all.addAll(reserve.ids("cs"));assertEquals(12,all.size());
  for(int n=0;n<all.size();n++){String id=all.get(n);assertTrue(ids.add(id));assertTrue(stems.add(norm(reserve.prompt(id,"en").text())));assertTrue(reserve.check(id,expected.get(n)).correct());}
 }
}
