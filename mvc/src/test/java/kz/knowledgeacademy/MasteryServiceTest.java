package kz.knowledgeacademy;

import java.time.Instant;
import java.util.List;
import kz.knowledgeacademy.bank.QuestionBank;
import kz.knowledgeacademy.learning.MasteryService;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class MasteryServiceTest {
    private MasteryService.Event e(String id,boolean correct,boolean first,Integer help){
        return new MasteryService.Event("fm",id,1,correct,first,help,Instant.EPOCH);
    }
    @Test void unknownAndAssistedAreNeverIndependentAndRetriesDoNotRewriteFirst(){
        var data=MasteryService.summarize(List.of("A","B","C","D"),List.of(e("A",true,true,null),e("B",true,true,2),e("C",false,true,0),e("C",true,false,0),e("D",true,true,0)));
        assertEquals(new MasteryService.Evidence(4,2,1,1,1),data);
        assertEquals("insufficient",data.status());
    }
    @Test void adaptsOnlyWithComparableScaleAndThreeIndependentFirstAttempts(){
        var items=List.of(new QuestionBank.SkillItem(1,"A","x","L2"),new QuestionBank.SkillItem(2,"B","x","L1"),new QuestionBank.SkillItem(3,"C","x","L2"),new QuestionBank.SkillItem(4,"D","x","L1"),new QuestionBank.SkillItem(5,"E","x","L3"),new QuestionBank.SkillItem(6,"F","x","Hard"));
        assertEquals(5,MasteryService.adaptive(items,1,List.of(e("A",true,true,0),e("B",true,true,0),e("C",true,true,0))).orElseThrow());
        assertEquals(4,MasteryService.adaptive(items,1,List.of(e("A",false,true,0),e("B",false,true,0),e("C",true,true,0))).orElseThrow());
        assertTrue(MasteryService.adaptive(items,1,List.of(e("A",true,true,0),e("B",true,true,1),e("C",true,true,null))).isEmpty());
    }
}
