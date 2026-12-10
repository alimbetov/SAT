package kz.knowledgeacademy;

import kz.knowledgeacademy.bank.QuestionBank;
import org.junit.jupiter.api.Test;
import tools.jackson.databind.ObjectMapper;
import static org.junit.jupiter.api.Assertions.*;

class ExtraLessonTest {
    @Test void entireCanonicalExtraBankMapsInEveryLanguage(){
        var bank=new QuestionBank(new ObjectMapper());
        for(String lang:new String[]{"ru","kk","en"}){
            int extras=0,graphs=0,triangles=0,traces=0,transfers=0;
            for(var b:bank.banks())for(int i=1;i<=b.count();i++){
                var lesson=bank.extra(b.id(),i,lang);
                if(lesson.isEmpty())continue;
                var e=lesson.get();extras++;
                assertFalse(e.concept().isBlank(),b.id()+"/"+i);
                assertFalse(e.steps().isEmpty());
                assertFalse(e.check().isBlank());
                assertFalse(e.trap().isBlank());
                assertFalse(e.alternative().isBlank());
                if(!e.graphJson().isBlank())graphs++;
                if(!e.triangleJson().isBlank())triangles++;
                if(!e.traceJson().isBlank())traces++;
                if(!e.transferPrompt().isBlank())transfers++;
            }
            assertEquals(271,extras);assertEquals(23,graphs);assertEquals(5,triangles);assertEquals(21,traces);assertEquals(271,transfers);
        }
    }
    @Test void transferUsesSeparateAnswer(){
        var bank=new QuestionBank(new ObjectMapper());
        assertTrue(bank.checkTransfer("fm",1,"en","5/6").orElseThrow().correct());
        assertFalse(bank.checkTransfer("fm",1,"en","7/8").orElseThrow().correct());
    }
}
