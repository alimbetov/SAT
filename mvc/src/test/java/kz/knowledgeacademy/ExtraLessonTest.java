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
            assertEquals(291,extras);assertEquals(23,graphs);assertEquals(5,triangles);assertEquals(21,traces);assertEquals(291,transfers);
        }
    }
    @Test void algebraLinearEquationsExtraAndTransferKeys(){
        var bank=new QuestionBank(new ObjectMapper());
        var expected=java.util.List.of("5","0","7","-5","10","22","6","9","0","6","7","5","5","18","9","infinite","0","9","1","8/3");
        for(String lang:new String[]{"ru","kk","en"})for(int n=1;n<=20;n++){
            var lesson=bank.extra("da",n,lang).orElseThrow();
            assertEquals(3,lesson.steps().size());
            assertTrue(bank.checkTransfer("da",n,lang,expected.get(n-1)).orElseThrow().correct());
            assertFalse(bank.checkTransfer("da",n,lang,"wrong answer").orElseThrow().correct());
            var q=bank.question("da",n,lang);
            assertEquals(q.options().size(),lesson.options().size());
        }
    }
    @Test void transferUsesSeparateAnswer(){
        var bank=new QuestionBank(new ObjectMapper());
        assertTrue(bank.checkTransfer("fm",1,"en","5/6").orElseThrow().correct());
        assertFalse(bank.checkTransfer("fm",1,"en","7/8").orElseThrow().correct());
    }
}
