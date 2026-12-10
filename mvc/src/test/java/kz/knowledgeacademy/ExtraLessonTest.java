package kz.knowledgeacademy;

import kz.knowledgeacademy.bank.QuestionBank;
import org.junit.jupiter.api.Test;
import tools.jackson.databind.ObjectMapper;
import static org.junit.jupiter.api.Assertions.*;

class ExtraLessonTest {
    @Test void releaseR2AEnglishAndEquivalentExpressions(){
        var bank=new QuestionBank(new ObjectMapper());
        var primary=java.util.List.of("buses","on","bored","believe","working","locking","did not disclose","Were the supplier to withdraw, we would need a backup plan.");
        var transfer=java.util.List.of("classes","on","annoyed","know","getting up","meeting","came","Were");
        for(String lang:new String[]{"ru","kk","en"}){
            for(int n=109;n<=116;n++){
                assertTrue(bank.check("ef",n,lang,primary.get(n-109)).correct(),"ef/"+n);
                var e=bank.extra("ef",n,lang).orElseThrow();
                assertEquals(4,e.options().size());assertFalse(e.mnemonic().isBlank());assertFalse(e.recallPrompt().isBlank());
                for(int d=1;d<=3;d++)assertFalse(bank.progressiveHint("ef",n,lang,d).orElseThrow().isBlank());
                assertTrue(bank.checkTransfer("ef",n,lang,transfer.get(n-109)).orElseThrow().correct());
                assertFalse(bank.checkTransfer("ef",n,lang,"wrong answer").orElseThrow().correct());
            }
            for(int n:new int[]{21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40}){
                var distinct=new java.util.HashSet<String>();
                for(int d=1;d<=3;d++)assertTrue(distinct.add(bank.progressiveHint("dv",n,lang,d).orElseThrow()),"dv/"+n);
                assertEquals(3,distinct.size());
            }
            int guided=0;
            for(var b:bank.banks())for(int n=1;n<=b.count();n++){
                boolean complete=true;
                for(int d=1;d<=3;d++)complete &= bank.progressiveHint(b.id(),n,lang,d).isPresent();
                if(complete)guided++;
            }
            assertEquals(1301,guided);
        }
    }
    @Test void advancedQuadraticPolynomialExponentialHints(){
        var bank=new QuestionBank(new ObjectMapper());
        for(String lang:new String[]{"en","ru","kk"})for(int n:new int[]{41,42,43,44,45,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115,116,117,118,119,120,121,122,123,124,125,126,127,128,129,130,131,132,133,134,135,136,137,138,139,140}){
            var distinct=new java.util.HashSet<String>();
            for(int depth=1;depth<=3;depth++){
                var hint=bank.progressiveHint("dv",n,lang,depth).orElseThrow();
                assertFalse(hint.isBlank(),"dv/"+n);
                assertTrue(distinct.add(hint),"dv/"+n);
            }
        }
    }
    @Test void englishFoundationMilestoneR2BD(){
        var bank=new QuestionBank(new ObjectMapper());
        var primary=java.util.List.of("teachers'","can","How many","Write","ones","ago","do","Whose","the station is","will be taking","so that","had been waiting","had the manager made","knew","cannot have","The clearer");
        var transfer=java.util.List.of("nurses'","can","How many","Open","ones","ago","do","Whose","it is","will be flying","so that","had been walking","had he opened","lived","cannot have","The sooner");
        for(String lang:new String[]{"en","ru","kk"})for(int n=117;n<=132;n++){
            assertTrue(bank.check("ef",n,lang,primary.get(n-117)).correct(),"ef/"+n);
            var e=bank.extra("ef",n,lang).orElseThrow();
            assertEquals(4,e.options().size());assertFalse(e.mnemonic().isBlank());assertFalse(e.recallPrompt().isBlank());
            for(int d=1;d<=3;d++)assertFalse(bank.progressiveHint("ef",n,lang,d).orElseThrow().isBlank());
            assertTrue(bank.checkTransfer("ef",n,lang,transfer.get(n-117)).orElseThrow().correct());
        }
    }
    @Test void advancedRationalAndRadicalHints(){
        var bank=new QuestionBank(new ObjectMapper());
        for(String lang:new String[]{"en","ru","kk"})for(int n:new int[]{141,142,143,144,145,146,147,148,149,150,151,152,153,154,155,156,157,158,159,160,161,162,163,164,165,166,167,168,169,170,171,172,173,174,175,176,177,178,179,180}){
            var distinct=new java.util.HashSet<String>();
            for(int depth=1;depth<=3;depth++){
                var hint=bank.progressiveHint("dv",n,lang,depth).orElseThrow();
                assertFalse(hint.isBlank(),"dv/"+n);
                assertTrue(distinct.add(hint),"dv/"+n);
            }
        }
    }
    @Test void allAdvancedMathHasIndividualLocalizedHints(){
        var bank=new QuestionBank(new ObjectMapper());
        for(String lang:new String[]{"en","ru","kk"})for(int n=1;n<=180;n++){
            var distinct=new java.util.HashSet<String>();
            for(int depth=1;depth<=3;depth++){
                var hint=bank.progressiveHint("dv",n,lang,depth).orElseThrow();
                assertFalse(hint.isBlank(),"dv/"+n);
                assertTrue(distinct.add(hint),"dv/"+n);
            }
        }
    }
    @Test void geometryAreaVolumeAndCirclesHints(){
        var bank=new QuestionBank(new ObjectMapper());
        for(String lang:new String[]{"en","ru","kk"})for(int n:new int[]{1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40}){
            var distinct=new java.util.HashSet<String>();
            for(int depth=1;depth<=3;depth++){
                var hint=bank.progressiveHint("dg",n,lang,depth).orElseThrow();
                assertFalse(hint.isBlank(),"dg/"+n);
                assertTrue(distinct.add(hint),"dg/"+n);
            }
        }
    }
    @Test void allGeometryHasIndividualLocalizedHints(){
        var bank=new QuestionBank(new ObjectMapper());
        for(String lang:new String[]{"en","ru","kk"})for(int n=1;n<=80;n++){
            var distinct=new java.util.HashSet<String>();
            for(int depth=1;depth<=3;depth++){
                var hint=bank.progressiveHint("dg",n,lang,depth).orElseThrow();
                assertFalse(hint.isBlank(),"dg/"+n);
                assertTrue(distinct.add(hint),"dg/"+n);
            }
        }
    }
    @Test void mathDiagnosticAdvancedR3C1Hints(){
        var bank=new QuestionBank(new ObjectMapper());
        for(String lang:new String[]{"en","ru","kk"})for(int n=1;n<=20;n++){
            var distinct=new java.util.HashSet<String>();
            for(int depth=1;depth<=3;depth++){
                var hint=bank.progressiveHint("dm",n,lang,depth).orElseThrow();
                assertFalse(hint.isBlank(),"dm/"+n);
                assertTrue(distinct.add(hint),"dm/"+n);
            }
        }
    }
    @Test void mathDiagnosticAdvancedAlgebraAllHints(){
        var bank=new QuestionBank(new ObjectMapper());
        for(String lang:new String[]{"en","ru","kk"})for(int n=1;n<=65;n++){
            var distinct=new java.util.HashSet<String>();
            for(int d=1;d<=3;d++){
                var hint=bank.progressiveHint("dm",n,lang,d).orElseThrow();
                assertFalse(hint.isBlank(),"dm/"+n);
                assertTrue(distinct.add(hint),"dm/"+n);
            }
        }
    }
    @Test void mathDiagnosticPsdLocalizedHints(){
        var bank=new QuestionBank(new ObjectMapper());
        for(String lang:new String[]{"en","ru","kk"})for(int n=66;n<=100;n++){
            var distinct=new java.util.HashSet<String>();
            for(int d=1;d<=3;d++){
                var hint=bank.progressiveHint("dm",n,lang,d).orElseThrow();
                assertFalse(hint.isBlank(),"dm/"+n);
                assertTrue(distinct.add(hint),"dm/"+n);
            }
        }
    }
    @Test void allCanonicalLessonsHaveThreeNonblankLocalizedHints(){
        var bank=new QuestionBank(new ObjectMapper());
        for(String lang:new String[]{"en","ru","kk"}){
            int count=0;
            for(var b:bank.banks())for(int n=1;n<=b.count();n++){
                var distinct=new java.util.HashSet<String>();
                for(int d=1;d<=3;d++){
                    var hint=bank.progressiveHint(b.id(),n,lang,d).orElseThrow();
                    assertFalse(hint.isBlank(),b.id()+"/"+n+"/"+d+"/"+lang);
                    assertTrue(distinct.add(hint.strip()),b.id()+"/"+n+"/"+d+"/"+lang);
                }
                count++;
            }
            assertEquals(1301,count);
        }
    }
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
            assertEquals(1301,extras);assertEquals(23,graphs);assertEquals(5,triangles);assertEquals(21,traces);assertEquals(1301,transfers);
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
    @Test void remainingAlgebraSkillsExtraAndTransferKeys(){
        var bank=new QuestionBank(new ObjectMapper());
        var expected=java.util.List.of("7","1","6","5","-2","11","11","3.75","2/5","8","2","-3/2","4","6","-6","0","9","5","-2/3","3","9","7","-6","37","2","3","12","6","2","1","5","3","5/2","10","9","-3","3","7","4","9","1","0","6","-5","0","1","-3","7","-4","6","-3","0","-3","4","7","1","1","4","-3","20","4","8","9","2","0","infinite","5","40","0","-4","4","5","6","5","6","1","infinite","20","6","16/3");
        assertEquals(80,expected.size());
        for(String lang:new String[]{"ru","kk","en"})for(int n=21;n<=100;n++){
            var lesson=bank.extra("da",n,lang).orElseThrow();
            assertEquals(3,lesson.steps().size(),"da/"+n);
            assertTrue(bank.checkTransfer("da",n,lang,expected.get(n-21)).orElseThrow().correct(),"da/"+n);
            assertFalse(bank.checkTransfer("da",n,lang,"wrong answer").orElseThrow().correct());
            assertEquals(bank.question("da",n,lang).options().size(),lesson.options().size());
            assertFalse(bank.question("da",n,lang).hint().isBlank());
        }
    }
    @Test void absoluteValueExtraAndTransferKeys(){
        var bank=new QuestionBank(new ObjectMapper());
        var expected=java.util.List.of("17","-7","5","5","-6","7","1","0","-8","3","5","3","6","1","7","6","3","21","3","9");
        for(String lang:new String[]{"ru","kk","en"})for(int n=1;n<=20;n++){
            var lesson=bank.extra("dv",n,lang).orElseThrow();
            assertEquals(3,lesson.steps().size());
            assertTrue(bank.checkTransfer("dv",n,lang,expected.get(n-1)).orElseThrow().correct(),"dv/"+n);
            assertFalse(bank.checkTransfer("dv",n,lang,"wrong answer").orElseThrow().correct());
            assertEquals(bank.question("dv",n,lang).options().size(),lesson.options().size());
            assertFalse(bank.question("dv",n,lang).hint().isBlank());
        }
    }
    @Test void expressionsAndExponentialExtraTransferKeys(){
        var bank=new QuestionBank(new ObjectMapper());
        var expected=java.util.List.of("7","8","-14","-3","8","6","11","10","14","9","7","13","-7","6","-24","0","9","12","5","35","1.09","0.65","420","-13","0.82","840","675","360","7.5","25","1.5","1.25","726","300","30","-4","2","3","0.88","10");
        for(String lang:new String[]{"ru","kk","en"})for(int n=21;n<=60;n++){
            var lesson=bank.extra("dv",n,lang).orElseThrow();
            assertEquals(3,lesson.steps().size(),"dv/"+n);
            assertTrue(bank.checkTransfer("dv",n,lang,expected.get(n-21)).orElseThrow().correct(),"dv/"+n);
            assertFalse(bank.checkTransfer("dv",n,lang,"wrong answer").orElseThrow().correct());
            assertEquals(bank.question("dv",n,lang).options().size(),lesson.options().size());
            assertFalse(bank.question("dv",n,lang).hint().isBlank());
        }
    }
    @Test void nonlinearExtraTransferKeys(){
        var bank=new QuestionBank(new ObjectMapper());
        var expected=java.util.List.of("2","3","7","4","-9","4","8","4","1","5","5","6","-16","5","4","2","0","3","-25","3","33","1.5","-9","13","-7","75","8","-5","11","3","3","8","11","6","-9","11","12","0.8","6","3");
        for(String lang:new String[]{"ru","kk","en"})for(int n=61;n<=100;n++){
            var lesson=bank.extra("dv",n,lang).orElseThrow();
            assertEquals(3,lesson.steps().size(),"dv/"+n);
            assertTrue(bank.checkTransfer("dv",n,lang,expected.get(n-61)).orElseThrow().correct(),"dv/"+n);
            assertFalse(bank.checkTransfer("dv",n,lang,"wrong answer").orElseThrow().correct());
            assertEquals(bank.question("dv",n,lang).options().size(),lesson.options().size());
            assertFalse(bank.question("dv",n,lang).hint().isBlank());
        }
    }
    @Test void polynomialAndQuadraticExtraTransferKeys(){
        var bank=new QuestionBank(new ObjectMapper());
        var expected=java.util.List.of("8","-8","0","1","35","0","11","1","9","-2","1","2","23","48","-5","0","10","3","-6","27","9","-6","7","3","0","12","12","3","2","2","11","7","16","-5","6","-11","7","5","5","5");
        for(String lang:new String[]{"ru","kk","en"})for(int n=101;n<=140;n++){
            var lesson=bank.extra("dv",n,lang).orElseThrow();
            assertEquals(3,lesson.steps().size(),"dv/"+n);
            assertTrue(bank.checkTransfer("dv",n,lang,expected.get(n-101)).orElseThrow().correct(),"dv/"+n);
            assertFalse(bank.checkTransfer("dv",n,lang,"wrong answer").orElseThrow().correct());
            assertEquals(bank.question("dv",n,lang).options().size(),lesson.options().size());
            assertFalse(bank.question("dv",n,lang).hint().isBlank());
        }
    }
    @Test void radicalsAndRationalExtraTransferKeys(){
        var bank=new QuestionBank(new ObjectMapper());
        var expected=java.util.List.of("7","9","9","32","4","9","10","0","121","6","6","11","6","27","5","0","22","84","9","5","12","8","10","4","24","11/2","0","7","0","4","-4","3/2","-7","25/3","3/8","0","11","5/2","2","9");
        for(String lang:new String[]{"ru","kk","en"})for(int n=141;n<=180;n++){
            var lesson=bank.extra("dv",n,lang).orElseThrow();
            assertEquals(3,lesson.steps().size(),"dv/"+n);
            assertTrue(bank.checkTransfer("dv",n,lang,expected.get(n-141)).orElseThrow().correct(),"dv/"+n);
            assertFalse(bank.checkTransfer("dv",n,lang,"wrong answer").orElseThrow().correct());
            assertEquals(bank.question("dv",n,lang).options().size(),lesson.options().size());
            assertFalse(bank.question("dv",n,lang).hint().isBlank());
        }
    }
    @Test void areaVolumeExtraTransferKeys(){
        var bank=new QuestionBank(new ObjectMapper());
        var expected=java.util.List.of("36","64","48","22","49","90","80","66","9","27","54","45","42","120","6.25","36","72","74","5","2");
        for(String lang:new String[]{"ru","kk","en"})for(int n=1;n<=20;n++){
            var lesson=bank.extra("dg",n,lang).orElseThrow();
            assertEquals(3,lesson.steps().size());
            assertTrue(bank.checkTransfer("dg",n,lang,expected.get(n-1)).orElseThrow().correct(),"dg/"+n);
            assertFalse(bank.checkTransfer("dg",n,lang,"wrong answer").orElseThrow().correct());
            assertEquals(bank.question("dg",n,lang).options().size(),lesson.options().size());
        }
    }
    @Test void remainingGeometryExtraTransferKeys(){
        var bank=new QuestionBank(new ObjectMapper());
        var expected=java.util.List.of("18","16","36","1/4","2","7","4","70","90","2","150","6","16","5","10","15","5","3","36","4","107","127","80","109","76","21","52","10","2","90","43","63","81","42","21","70","76","24","-3","28","13","17","7/25","9","18","0.75","66","12","15/17","8/17","25","12","8/17","13","22","41","3/5","21","62","15");
        assertEquals(60,expected.size());
        for(String lang:new String[]{"ru","kk","en"})for(int n=21;n<=80;n++){
            var lesson=bank.extra("dg",n,lang).orElseThrow();
            assertEquals(3,lesson.steps().size());
            assertTrue(bank.checkTransfer("dg",n,lang,expected.get(n-21)).orElseThrow().correct(),"dg/"+n);
            assertFalse(bank.checkTransfer("dg",n,lang,"wrong answer").orElseThrow().correct());
            assertEquals(bank.question("dg",n,lang).options().size(),lesson.options().size());
        }
    }
    @Test void ratiosAndPercentagesExtraTransferKeys(){
        var bank=new QuestionBank(new ObjectMapper());
        var expected=java.util.List.of("4","21","6","9","6","195","3.5","15","7","42","108","25","16","540","5","1/40","52","84","6","48","28","1.22","27","68","24","120","358.4","7.2","30","44","150","198","15","144","50","34","33.1","200","70","100/3");
        assertEquals(40,expected.size());
        for(String lang:new String[]{"ru","kk","en"})for(int i=0;i<40;i++){
            int n=i<20?81+i:41+i-20;
            var lesson=bank.extra("dp",n,lang).orElseThrow();
            assertEquals(3,lesson.steps().size());
            assertTrue(bank.checkTransfer("dp",n,lang,expected.get(i)).orElseThrow().correct(),"dp/"+n);
            assertFalse(bank.checkTransfer("dp",n,lang,"wrong answer").orElseThrow().correct());
            assertEquals(bank.question("dp",n,lang).options().size(),lesson.options().size());
        }
    }
    @Test void progressiveHintPilotAndEnglishTransfers(){
        var bank=new QuestionBank(new ObjectMapper());
        for(String lang:new String[]{"ru","kk","en"}){
            for(int n=1;n<=40;n++)for(int depth=1;depth<=3;depth++)
                assertFalse(bank.progressiveHint("fm",n,lang,depth).orElseThrow().isBlank());
            for(int n=1;n<=40;n++)for(int depth=1;depth<=3;depth++)
                assertFalse(bank.progressiveHint("ef",n,lang,depth).orElseThrow().isBlank());
            assertTrue(bank.checkTransfer("ef",2,lang,"The").orElseThrow().correct());
            assertTrue(bank.checkTransfer("ef",3,lang,"She").orElseThrow().correct());
            var keys=java.util.List.of("Their","are","Is","closes","don\u0027t","does","him");
            for(int n=4;n<=10;n++)assertTrue(bank.checkTransfer("ef",n,lang,keys.get(n-4)).orElseThrow().correct(),"ef/"+n);
            var a2=java.util.List.of("is running","cleaned","was reading","will","mustn\u0027t","don\u0027t have to","lighter","the smallest","at","for");
            for(int n=11;n<=20;n++){assertTrue(bank.checkTransfer("ef",n,lang,a2.get(n-11)).orElseThrow().correct(),"ef/"+n);assertEquals(4,bank.extra("ef",n,lang).orElseThrow().options().size());}
            var b1=java.util.List.of("have lost","since","had","will stay","would ride","are published","was opened","was","interrupting","to leave");
            for(int n=21;n<=30;n++){assertTrue(bank.checkTransfer("ef",n,lang,b1.get(n-21)).orElseThrow().correct(),"ef/"+n);assertEquals(4,bank.extra("ef",n,lang).orElseThrow().options().size());}
            var b2=java.util.List.of("whose","which","Despite","Nevertheless","would have caught","must have","did we understand","Having finished","manage","be");
            for(int n=31;n<=40;n++){assertTrue(bank.checkTransfer("ef",n,lang,b2.get(n-31)).orElseThrow().correct(),"ef/"+n);assertEquals(4,bank.extra("ef",n,lang).orElseThrow().options().size());}
            // EXTRA transfer uses a noun phrase, unlike the legacy transfer with a clause.
            assertFalse(bank.checkTransfer("ef",33,lang,"Although").orElseThrow().correct());
        }
        assertFalse(bank.progressiveHint("tm",44,"en",1).orElseThrow().isBlank());
    }
    @Test void mixedAlgebraExtraR72A(){
        var bank=new QuestionBank(new ObjectMapper());
        var answers=java.util.List.of("6","7","4","3x+5=3x-2","2","7");
        var transfers=java.util.List.of("7","7","7","0","-3","-13");
        for(String lang:new String[]{"ru","kk","en"})for(int n=1;n<=6;n++){
            assertTrue(bank.check("mm",n,lang,answers.get(n-1)).correct(),"mm/"+n);
            assertTrue(bank.extra("mm",n,lang).isPresent(),"mm/"+n);
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("mm",n,lang,h).orElseThrow().isBlank());
            assertTrue(bank.checkTransfer("mm",n,lang,transfers.get(n-1)).orElseThrow().correct(),"mm/"+n);
            assertFalse(bank.checkTransfer("mm",n,lang,"wrong answer").orElseThrow().correct());
        }
    }
    @Test void mixedAlgebraExtraR72A2(){
        var bank=new QuestionBank(new ObjectMapper());
        var answers=java.util.List.of("y=4x-3","6","5/2","3/2","5","3","y=2x+1,\n\\quad y=2x-4","x<-3","7","(2,4)","17","A(t)=120+8t","4","9");
        var transfers=java.util.List.of("-14","7","-7/3","-7/4","9","4","0","z<-4","8","12","-23","129","4","11");
        for(String lang:new String[]{"ru","kk","en"})for(int n=7;n<=20;n++){
            assertTrue(bank.check("mm",n,lang,answers.get(n-7)).correct(),"mm/"+n);
            assertTrue(bank.extra("mm",n,lang).isPresent(),"mm/"+n);
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("mm",n,lang,h).orElseThrow().isBlank());
            assertTrue(bank.checkTransfer("mm",n,lang,transfers.get(n-7)).orElseThrow().correct(),"mm/"+n);
            assertFalse(bank.checkTransfer("mm",n,lang,"wrong answer").orElseThrow().correct());
        }
    }
    @Test void mixedAdvancedExtraR72A3Pilot(){
        var bank=new QuestionBank(new ObjectMapper());
        var transfers=java.util.List.of("5","-6","25");
        for(String lang:new String[]{"ru","kk","en"})for(int n=21;n<=23;n++){
            var lesson=bank.extra("mm",n,lang).orElseThrow();
            assertEquals(3,lesson.steps().size());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("mm",n,lang,h).orElseThrow().isBlank());
            assertTrue(bank.checkTransfer("mm",n,lang,transfers.get(n-21)).orElseThrow().correct(),"mm/"+n);
            assertFalse(bank.checkTransfer("mm",n,lang,"wrong answer").orElseThrow().correct());
            if(n==22)assertEquals(4,lesson.options().size());
        }
    }
    @Test void mixedAdvancedExtraR72A3Closure(){
        var bank=new QuestionBank(new ObjectMapper());
        var transfers=java.util.List.of("39","6","1","20","242","450","2","4","2","28","9","8","0","4","11","16","8");
        for(String lang:new String[]{"ru","kk","en"})for(int n=24;n<=40;n++){
            var lesson=bank.extra("mm",n,lang).orElseThrow();
            assertEquals(3,lesson.steps().size(),"mm/"+n);
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("mm",n,lang,h).orElseThrow().isBlank());
            assertTrue(bank.checkTransfer("mm",n,lang,transfers.get(n-24)).orElseThrow().correct(),"mm/"+n);
            assertFalse(bank.checkTransfer("mm",n,lang,"wrong answer").orElseThrow().correct());
            assertEquals(bank.question("mm",n,lang).options().size(),lesson.options().size(),"mm/"+n);
        }
    }
    @Test void mixedDataAnalysisExtraR72A4(){
        var bank=new QuestionBank(new ObjectMapper());
        var transfers=java.util.List.of("12","60","105","154","120","25","10","13","8","8","4","B","16","3","2/5","1/3","A","51","3","B");
        for(String lang:new String[]{"ru","kk","en"})for(int n=41;n<=60;n++){
            var lesson=bank.extra("mm",n,lang).orElseThrow();
            assertEquals(3,lesson.steps().size(),"mm/"+n);
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("mm",n,lang,h).orElseThrow().isBlank());
            assertTrue(bank.checkTransfer("mm",n,lang,transfers.get(n-41)).orElseThrow().correct(),"mm/"+n);
            assertFalse(bank.checkTransfer("mm",n,lang,"wrong answer").orElseThrow().correct());
            assertEquals(bank.question("mm",n,lang).options().size(),lesson.options().size(),"mm/"+n);
        }
    }
    @Test void mixedGeometryExtraR72A5Pilot(){
        var bank=new QuestionBank(new ObjectMapper());
        var answers=java.util.List.of("84","28","35","96","12π","25π","4π","6π","90°","(x-3)^2+(y+2)^2=25");
        var transfers=java.util.List.of("104","34","60","150","22","49","6","8","52","7");
        for(String lang:new String[]{"ru","kk","en"})for(int n=61;n<=70;n++){
            assertTrue(bank.check("mm",n,lang,answers.get(n-61)).correct(),"mm/"+n);
            assertTrue(bank.extra("mm",n,lang).isPresent(),"mm/"+n);
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("mm",n,lang,h).orElseThrow().isBlank());
            assertTrue(bank.checkTransfer("mm",n,lang,transfers.get(n-61)).orElseThrow().correct(),"mm/"+n);
            assertFalse(bank.checkTransfer("mm",n,lang,"wrong answer").orElseThrow().correct());
        }
    }
    @Test void timedMathExtraR72BPilot(){
        var bank=new QuestionBank(new ObjectMapper());
        var answers=java.util.List.of("5","2","y=-3x+8","7","x\\ge-3","(x+3)(x+4)");
        var transfers=java.util.List.of("7","-3","-1","12","-5","4");
        for(String lang:new String[]{"ru","kk","en"})for(int n=1;n<=6;n++){
            assertTrue(bank.check("tm",n,lang,answers.get(n-1)).correct(),"tm/"+n);
            assertTrue(bank.extra("tm",n,lang).isPresent(),"tm/"+n);
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("tm",n,lang,h).orElseThrow().isBlank());
            assertTrue(bank.checkTransfer("tm",n,lang,transfers.get(n-1)).orElseThrow().correct(),"tm/"+n);
            assertFalse(bank.checkTransfer("tm",n,lang,"wrong answer").orElseThrow().correct());
        }
    }
    @Test void timedMathExtraR72B2(){
        var bank=new QuestionBank(new ObjectMapper());
        var answers=java.util.List.of("5","(-2,-9)","3","900(0.88)^t","24","-4 and 4","120","Mean","51%–57%");
        var transfers=java.util.List.of("8","7","3","450","52","7","156","4","72");
        for(String lang:new String[]{"ru","kk","en"})for(int n=7;n<=15;n++){
            assertTrue(bank.check("tm",n,lang,answers.get(n-7)).correct(),"tm/"+n);
            assertTrue(bank.extra("tm",n,lang).isPresent(),"tm/"+n);
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("tm",n,lang,h).orElseThrow().isBlank());
            assertTrue(bank.checkTransfer("tm",n,lang,transfers.get(n-7)).orElseThrow().correct(),"tm/"+n);
            assertFalse(bank.checkTransfer("tm",n,lang,"wrong answer").orElseThrow().correct());
        }
    }
    @Test void timedMathExtraR72B4(){
        var bank=new QuestionBank(new ObjectMapper());
        var answers=java.util.List.of("6","3","12/5","6","25","k=8 or k=-4");
        var transfers=java.util.List.of("4","-8/5","4","6","22","-2");
        for(String lang:new String[]{"ru","kk","en"})for(int n=23;n<=28;n++){
            assertTrue(bank.check("tm",n,lang,answers.get(n-23)).correct(),"tm/"+n);
            assertTrue(bank.extra("tm",n,lang).isPresent(),"tm/"+n);
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("tm",n,lang,h).orElseThrow().isBlank());
            assertTrue(bank.checkTransfer("tm",n,lang,transfers.get(n-23)).orElseThrow().correct(),"tm/"+n);
            assertFalse(bank.checkTransfer("tm",n,lang,"wrong answer").orElseThrow().correct());
        }
    }
    @Test void satMathExtraR72C1(){
        var bank=new QuestionBank(new ObjectMapper());
        var answers=java.util.List.of("1/4","5","2");
        var transfers=java.util.List.of("-9/7","6","3");
        for(String lang:new String[]{"ru","kk","en"})for(int i=0;i<3;i++){
            int n=11+i;
            assertTrue(bank.check("sm",n,lang,answers.get(i)).correct(),"sm/"+n);
            assertTrue(bank.extra("sm",n,lang).isPresent(),"sm/"+n);
            for(int depth=1;depth<=3;depth++)assertFalse(bank.progressiveHint("sm",n,lang,depth).orElseThrow().isBlank());
            assertTrue(bank.checkTransfer("sm",n,lang,transfers.get(i)).orElseThrow().correct(),"sm/"+n);
            assertFalse(bank.checkTransfer("sm",n,lang,"wrong answer").orElseThrow().correct());
        }
        assertFalse(bank.progressiveHint("sm",15,"en",1).orElseThrow().isBlank());
    }
    @Test void computerScienceProgressiveHintsR74A1(){
        var bank=new QuestionBank(new ObjectMapper());
        int[] positions={1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20};
        for(String lang:new String[]{"ru","kk","en"})for(int n:positions){
            var hints=new java.util.HashSet<String>();
            for(int depth=1;depth<=3;depth++){
                String hint=bank.progressiveHint("cs",n,lang,depth).orElseThrow();
                assertFalse(hint.isBlank(),"cs/"+n+"/"+depth+"/"+lang);
                assertTrue(hints.add(hint),"duplicate hint cs/"+n+"/"+lang);
            }
        }
    }
    @Test void computerScienceProgressiveHintsR74A2(){
        var bank=new QuestionBank(new ObjectMapper());
        int[] positions={21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40};
        for(String lang:new String[]{"ru","kk","en"})for(int n:positions){
            var hints=new java.util.HashSet<String>();
            for(int depth=1;depth<=3;depth++){
                String hint=bank.progressiveHint("cs",n,lang,depth).orElseThrow();
                assertFalse(hint.isBlank(),"cs/"+n+"/"+depth+"/"+lang);
                assertTrue(hints.add(hint),"duplicate hint cs/"+n+"/"+lang);
            }
        }
    }
    @Test void computerScienceProgressiveHintsR74A3(){
        var bank=new QuestionBank(new ObjectMapper());
        int[] positions={41,42,43,44,45,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60};
        for(String lang:new String[]{"ru","kk","en"})for(int n:positions){
            var hints=new java.util.HashSet<String>();
            for(int depth=1;depth<=3;depth++){
                String hint=bank.progressiveHint("cs",n,lang,depth).orElseThrow();
                assertFalse(hint.isBlank(),"cs/"+n+"/"+depth+"/"+lang);
                assertTrue(hints.add(hint),"duplicate hint cs/"+n+"/"+lang);
            }
        }
    }
    @Test void computerScienceProgressiveHintsR74A4(){
        var bank=new QuestionBank(new ObjectMapper());
        int[] positions={61,62,63,64,65,66,67,68,69,70,71,72,73,74,75,76,77,78,79,80};
        for(String lang:new String[]{"ru","kk","en"})for(int n:positions){
            var hints=new java.util.HashSet<String>();
            for(int depth=1;depth<=3;depth++){
                String hint=bank.progressiveHint("cs",n,lang,depth).orElseThrow();
                assertFalse(hint.isBlank(),"cs/"+n+"/"+depth+"/"+lang);
                assertTrue(hints.add(hint),"duplicate hint cs/"+n+"/"+lang);
            }
        }
    }
    @Test void computerScienceProgressiveHintsR74A5FullClosure(){
        var bank=new QuestionBank(new ObjectMapper());
        for(String lang:new String[]{"ru","kk","en"})for(int n=1;n<=100;n++){
            var hints=new java.util.HashSet<String>();
            for(int depth=1;depth<=3;depth++){
                String hint=bank.progressiveHint("cs",n,lang,depth).orElseThrow();
                assertFalse(hint.isBlank(),"cs/"+n+"/"+depth+"/"+lang);
                assertTrue(hints.add(hint),"duplicate hint cs/"+n+"/"+lang);
            }
        }
    }
    @Test void diagnosticA1ProgressiveHintsAndTransfers(){
        var bank=new QuestionBank(new ObjectMapper());
        var keys=java.util.List.of("watches","drink","play","does","does","an","children","those","an","the");
        for(String lang:new String[]{"ru","kk","en"}){
            for(int n=1;n<=10;n++){
                for(int depth=1;depth<=3;depth++)assertFalse(bank.progressiveHint("de",n,lang,depth).orElseThrow().isBlank());
                assertEquals(4,bank.extra("de",n,lang).orElseThrow().options().size());
                assertTrue(bank.checkTransfer("de",n,lang,keys.get(n-1)).orElseThrow().correct(),"de/"+n);
                assertFalse(bank.checkTransfer("de",n,lang,"wrong answer").orElseThrow().correct());
            }
            for(int n=1;n<=5;n++)for(int depth=1;depth<=3;depth++)
                assertFalse(bank.progressiveHint("pi",n,lang,depth).orElseThrow().isBlank());
        }
    }
    @Test void diagnosticA1Closure(){
        var bank=new QuestionBank(new ObjectMapper());
        var keys=java.util.List.of("There is","There are","under","aren\u0027t","are","my","his","can","Can","Do");
        var pilot=java.util.List.of("am","are","isn\u0027t","Is","are");
        for(String lang:new String[]{"ru","kk","en"}){
            for(int n=11;n<=20;n++){assertTrue(bank.checkTransfer("de",n,lang,keys.get(n-11)).orElseThrow().correct());for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("de",n,lang,h).orElseThrow().isBlank());}
            for(int n=6;n<=10;n++){assertTrue(bank.checkTransfer("pi",n,lang,pilot.get(n-6)).orElseThrow().correct());for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("pi",n,lang,h).orElseThrow().isBlank());}
        }
    }
    @Test void diagnosticA2TensesAndFuture(){
        var bank=new QuestionBank(new ObjectMapper());
        var keys=java.util.List.of("cycles","are writing","is barking","know","is reading","is going to fall","will help","are going to visit","will call","will be");
        var pilot=java.util.List.of("went","write","didn't","completed","rented");
        for(String lang:new String[]{"ru","kk","en"}){
            for(int n=21;n<=30;n++){assertTrue(bank.checkTransfer("de",n,lang,keys.get(n-21)).orElseThrow().correct(),"de/"+n);assertEquals(4,bank.extra("de",n,lang).orElseThrow().options().size());for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("de",n,lang,h).orElseThrow().isBlank());}
            for(int n=11;n<=15;n++){assertTrue(bank.checkTransfer("pi",n,lang,pilot.get(n-11)).orElseThrow().correct(),"pi/"+n);assertEquals(4,bank.extra("pi",n,lang).orElseThrow().options().size());for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("pi",n,lang,h).orElseThrow().isBlank());}
        }
    }
    @Test void qualityGazA2QuantifiersAndStudyDesign(){
        var bank=new QuestionBank(new ObjectMapper());
        var english=java.util.List.of("many","little","heavier","smallest","fewer");
        var design=java.util.List.of("experiment","association","yes","2","confounder");
        for(String lang:new String[]{"ru","kk","en"})for(int i=0;i<5;i++){
            for(String code:new String[]{"de","dp"}){
                int n=(code.equals("de")?31:11)+i;
                String expected=(code.equals("de")?english:design).get(i);
                assertEquals(4,bank.extra(code,n,lang).orElseThrow().options().size());
                assertTrue(bank.checkTransfer(code,n,lang,expected).orElseThrow().correct(),code+"/"+n);
                assertFalse(bank.checkTransfer(code,n,lang,"wrong answer").orElseThrow().correct());
                for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint(code,n,lang,h).orElseThrow().isBlank());
            }
        }
    }
    @Test void qualityGazA2ModalsAndStudyDesignClosure(){
        var bank=new QuestionBank(new ObjectMapper());
        var english=java.util.List.of("must","should","could","arrives","because");
        var design=java.util.List.of("5","placebo","no","observational","2");
        for(String lang:new String[]{"ru","kk","en"})for(int i=0;i<5;i++){
            for(String code:new String[]{"de","dp"}){
                int n=(code.equals("de")?36:16)+i;
                String expected=(code.equals("de")?english:design).get(i);
                assertTrue(bank.checkTransfer(code,n,lang,expected).orElseThrow().correct(),code+"/"+n);
                assertFalse(bank.checkTransfer(code,n,lang,"wrong answer").orElseThrow().correct());
                for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint(code,n,lang,h).orElseThrow().isBlank());
            }
        }
    }
    @Test void qualityGazB1TensesAndConditions(){
        var bank=new QuestionBank(new ObjectMapper());
        var keys=java.util.List.of("was reading","were eating","found","was","were having","will stay","would ride","will miss","were","trains");
        for(String lang:new String[]{"ru","kk","en"})for(int i=0;i<keys.size();i++){
            int n=41+i;
            assertTrue(bank.checkTransfer("de",n,lang,keys.get(i)).orElseThrow().correct(),"de/"+n);
            assertFalse(bank.checkTransfer("de",n,lang,"wrong answer").orElseThrow().correct());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("de",n,lang,h).orElseThrow().isBlank());
        }
    }
    @Test void qualityGazB1RelativePassiveReportedAndPerfect(){
        var bank=new QuestionBank(new ObjectMapper());
        var legacy=java.util.List.of("who","which","was","is","were","was","told","playing","to start","whether");
        var pilot=java.util.List.of("have read","went","has lived","ridden","for");
        for(String lang:new String[]{"ru","kk","en"}){
            for(int i=0;i<legacy.size();i++){int n=51+i;assertTrue(bank.checkTransfer("de",n,lang,legacy.get(i)).orElseThrow().correct(),"de/"+n);for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("de",n,lang,h).orElseThrow().isBlank());}
            for(int i=0;i<pilot.size();i++){int n=16+i;assertTrue(bank.checkTransfer("pi",n,lang,pilot.get(i)).orElseThrow().correct(),"pi/"+n);for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("pi",n,lang,h).orElseThrow().isBlank());}
        }
    }
    @Test void qualityGazObservationalStudiesClosure(){
        var bank=new QuestionBank(new ObjectMapper());
        var keys=java.util.List.of("observational","random assignment","association","5","school","causation","no","no","no","association");
        for(String lang:new String[]{"ru","kk","en"})for(int i=0;i<keys.size();i++){
            int n=i+1;assertTrue(bank.checkTransfer("dp",n,lang,keys.get(i)).orElseThrow().correct(),"dp/"+n);
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("dp",n,lang,h).orElseThrow().isBlank());
        }
    }
    @Test void qualityGazStatisticsNumericTransfers(){
        var bank=new QuestionBank(new ObjectMapper());
        int[] positions={23,24,25,26,31,32,33,35,38,39,40};
        var keys=java.util.List.of("7","4","9","56","11","3","12","15","75","13","20");
        for(String lang:new String[]{"ru","kk","en"})for(int i=0;i<keys.size();i++){
            int n=positions[i];assertTrue(bank.checkTransfer("dp",n,lang,keys.get(i)).orElseThrow().correct(),"dp/"+n);
            assertFalse(bank.checkTransfer("dp",n,lang,"wrong answer").orElseThrow().correct());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("dp",n,lang,h).orElseThrow().isBlank());
        }
    }
    @Test void diagnosticB2PerfectAndConditionals(){
        var bank=new QuestionBank(new ObjectMapper());
        var keys=java.util.List.of("had started","will have finished","had been waiting","had completed","had forgotten","would have caught","would have replied","wouldn't be","wouldn't have missed","would be");
        for(String lang:new String[]{"ru","kk","en"})for(int n=61;n<=70;n++){
            assertTrue(bank.checkTransfer("de",n,lang,keys.get(n-61)).orElseThrow().correct(),"de/"+n);
            assertFalse(bank.checkTransfer("de",n,lang,"wrong answer").orElseThrow().correct());
            assertEquals(4,bank.extra("de",n,lang).orElseThrow().options().size());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("de",n,lang,h).orElseThrow().isBlank());
        }
    }
    @Test void diagnosticB2FinalClosure(){
        var bank=new QuestionBank(new ObjectMapper());
        var legacy=java.util.List.of("shortened","was accepted","fixed","to repeat","is being painted","Although","Despite","did she","had","who");
        var pilot=java.util.List.of("can't","must have","should have","might","can't");
        for(String lang:new String[]{"ru","kk","en"}){
            for(int n=71;n<=80;n++){assertTrue(bank.checkTransfer("de",n,lang,legacy.get(n-71)).orElseThrow().correct(),"de/"+n);assertEquals(4,bank.extra("de",n,lang).orElseThrow().options().size());for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("de",n,lang,h).orElseThrow().isBlank());}
            for(int n=21;n<=25;n++){assertTrue(bank.checkTransfer("pi",n,lang,pilot.get(n-21)).orElseThrow().correct(),"pi/"+n);assertEquals(4,bank.extra("pi",n,lang).orElseThrow().options().size());for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("pi",n,lang,h).orElseThrow().isBlank());}
        }
    }
    @Test void algebraLinearEquationsProgressiveHints(){
        var bank=new QuestionBank(new ObjectMapper());
        for(String lang:new String[]{"ru","kk","en"})for(int n=1;n<=20;n++){
            assertTrue(bank.extra("da",n,lang).isPresent());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("da",n,lang,h).orElseThrow().isBlank(),"da/"+n);
        }
    }
    @Test void qualityGazStatisticsChoiceClosure(){
        var bank=new QuestionBank(new ObjectMapper());
        int[] positions={21,22,27,28,29,30,34,36,37};
        var keys=java.util.List.of("4","7","2","5","10","3","26.5","10","8");
        for(String lang:new String[]{"ru","kk","en"})for(int i=0;i<keys.size();i++){
            int n=positions[i];assertTrue(bank.checkTransfer("dp",n,lang,keys.get(i)).orElseThrow().correct(),"dp/"+n);
            assertFalse(bank.checkTransfer("dp",n,lang,"wrong answer").orElseThrow().correct());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("dp",n,lang,h).orElseThrow().isBlank());
        }
    }
    @Test void qualityGazTwoVariableClosure(){
        var bank=new QuestionBank(new ObjectMapper());
        var keys=java.util.List.of("positive","11","31","210","-5","15","0","6","no","3","negative","-7","extrapolation","14","32","yes","-0.8","12","6","B");
        for(String lang:new String[]{"ru","kk","en"})for(int i=0;i<keys.size();i++){
            int n=121+i;assertTrue(bank.checkTransfer("dp",n,lang,keys.get(i)).orElseThrow().correct(),"dp/"+n);
            assertFalse(bank.checkTransfer("dp",n,lang,"wrong answer").orElseThrow().correct());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("dp",n,lang,h).orElseThrow().isBlank());
        }
    }
    @Test void readingWritingInformationAndIdeas(){
        var bank=new QuestionBank(new ObjectMapper());
        var keys=java.util.Map.ofEntries(java.util.Map.entry(2,"A"),java.util.Map.entry(3,"B"),java.util.Map.entry(4,"B"),java.util.Map.entry(5,"A"),java.util.Map.entry(6,"B"),java.util.Map.entry(7,"A"),java.util.Map.entry(8,"A"),java.util.Map.entry(9,"B"),java.util.Map.entry(11,"A"),java.util.Map.entry(12,"A"),java.util.Map.entry(13,"A"),java.util.Map.entry(14,"B"),java.util.Map.entry(15,"A"),java.util.Map.entry(16,"B"));
        for(String lang:new String[]{"ru","kk","en"})for(int n=1;n<=16;n++){
            assertEquals(4,bank.extra("rw",n,lang).orElseThrow().options().size());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("rw",n,lang,h).orElseThrow().isBlank(),"rw/"+n);
            if(keys.containsKey(n)){assertTrue(bank.checkTransfer("rw",n,lang,keys.get(n)).orElseThrow().correct(),"rw/"+n);assertFalse(bank.checkTransfer("rw",n,lang,keys.get(n).equals("A")?"B":"A").orElseThrow().correct());}
        }
    }
    @Test void algebraTwoVariableEquationsProgressiveHints(){
        var bank=new QuestionBank(new ObjectMapper());
        for(String lang:new String[]{"ru","kk","en"})for(int n=21;n<=40;n++){
            assertTrue(bank.extra("da",n,lang).isPresent());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("da",n,lang,h).orElseThrow().isBlank(),"da/"+n);
        }
    }
    @Test void qualityGazProbabilityClosure(){
        var bank=new QuestionBank(new ObjectMapper());
        var keys=java.util.List.of("3/8","1/4","1/2","0.6","0.58","0.4","0.3","0.24","yes","2/3","0.4","30","2/3","1/4","0.14","0.6","0.19","0.4","4/9","no");
        for(String lang:new String[]{"ru","kk","en"})for(int i=0;i<keys.size();i++){
            int n=61+i;assertTrue(bank.checkTransfer("dp",n,lang,keys.get(i)).orElseThrow().correct(),"dp/"+n);
            assertFalse(bank.checkTransfer("dp",n,lang,"wrong answer").orElseThrow().correct());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("dp",n,lang,h).orElseThrow().isBlank());
        }
    }
    @Test void qualityGazSamplingClosure(){
        var bank=new QuestionBank(new ObjectMapper());
        var keys=java.util.List.of("600","random","64","49","0.5","no","generalization","6","600","yes","selection bias","0.5","12","4","0.7","no","school","no","33","0.5");
        for(String lang:new String[]{"ru","kk","en"})for(int i=0;i<keys.size();i++){
            int n=101+i;assertTrue(bank.checkTransfer("dp",n,lang,keys.get(i)).orElseThrow().correct(),"dp/"+n);
            assertFalse(bank.checkTransfer("dp",n,lang,"wrong answer").orElseThrow().correct());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("dp",n,lang,h).orElseThrow().isBlank());
        }
    }
    @Test void readingWritingCraftAndStructure(){
        var bank=new QuestionBank(new ObjectMapper());
        var keys=java.util.List.of("A","B","A","B","A","B","A","A","B","A","B","A","B","A","B","A","B");
        for(String lang:new String[]{"ru","kk","en"})for(int n=17;n<=33;n++){
            assertEquals(4,bank.extra("rw",n,lang).orElseThrow().options().size());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("rw",n,lang,h).orElseThrow().isBlank());
            String key=keys.get(n-17);
            assertTrue(bank.checkTransfer("rw",n,lang,key).orElseThrow().correct(),"rw/"+n);
            assertFalse(bank.checkTransfer("rw",n,lang,key.equals("A")?"B":"A").orElseThrow().correct());
        }
    }
    @Test void qualityGazSatMathLinearCore(){
        var bank=new QuestionBank(new ObjectMapper());
        var keys=java.util.List.of("3","7","1","8","-9","-3","3/2","-13","4","-3/4");
        for(String lang:new String[]{"ru","kk","en"})for(int i=0;i<keys.size();i++){
            int n=i+1;assertTrue(bank.checkTransfer("sm",n,lang,keys.get(i)).orElseThrow().correct(),"sm/"+n);
            assertFalse(bank.checkTransfer("sm",n,lang,"wrong answer").orElseThrow().correct());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("sm",n,lang,h).orElseThrow().isBlank());
        }
    }
    @Test void readingWritingExpressionOfIdeas(){
        var bank=new QuestionBank(new ObjectMapper());
        var keys=java.util.List.of("A","B","A","B","A","B","A","B","A","B","A","B");
        for(String lang:new String[]{"ru","kk","en"})for(int n=34;n<=45;n++){
            assertEquals(4,bank.extra("rw",n,lang).orElseThrow().options().size());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("rw",n,lang,h).orElseThrow().isBlank());
            String key=keys.get(n-34);
            assertTrue(bank.checkTransfer("rw",n,lang,key).orElseThrow().correct(),"rw/"+n);
            assertFalse(bank.checkTransfer("rw",n,lang,key.equals("A")?"B":"A").orElseThrow().correct());
        }
    }
    @Test void readingWritingStandardEnglishConventions(){
        var bank=new QuestionBank(new ObjectMapper());
        var keys=java.util.List.of("A","B","A","B","A","B","A","B","A","B","A","B","A","B","A");
        for(String lang:new String[]{"ru","kk","en"})for(int n=46;n<=60;n++){
            assertEquals(4,bank.extra("rw",n,lang).orElseThrow().options().size());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("rw",n,lang,h).orElseThrow().isBlank());
            String key=keys.get(n-46);
            assertTrue(bank.checkTransfer("rw",n,lang,key).orElseThrow().correct(),"rw/"+n);
            assertFalse(bank.checkTransfer("rw",n,lang,key.equals("A")?"B":"A").orElseThrow().correct());
        }
    }
    @Test void algebraLinearFunctionsProgressiveHints(){
        var bank=new QuestionBank(new ObjectMapper());
        for(String lang:new String[]{"ru","kk","en"})for(int n=41;n<=60;n++){
            assertTrue(bank.extra("da",n,lang).isPresent());
            for(int depth=1;depth<=3;depth++)assertFalse(bank.progressiveHint("da",n,lang,depth).orElseThrow().isBlank(),"da/"+n);
        }
    }
    @Test void algebraInequalitiesAndSystemsProgressiveHints(){
        var bank=new QuestionBank(new ObjectMapper());
        for(String lang:new String[]{"ru","kk","en"})for(int n=61;n<=100;n++){
            assertTrue(bank.extra("da",n,lang).isPresent());
            for(int depth=1;depth<=3;depth++)assertFalse(bank.progressiveHint("da",n,lang,depth).orElseThrow().isBlank(),"da/"+n);
        }
    }
    @Test void englishFoundationExpansionA1B2(){
        var bank=new QuestionBank(new ObjectMapper());
        var primary=java.util.List.of("enough","Don't","She always drinks tea.","were eating","shorter","may","who","used to","I had put","had left","have I seen","stored");
        var transfer=java.util.List.of("enough","Don't","is often","were eating","lighter","may","who","used to","I had left","had brought","have we faced","collected");
        for(String lang:new String[]{"ru","kk","en"})for(int n=41;n<=52;n++){
            assertTrue(bank.check("ef",n,lang,primary.get(n-41)).correct(),"ef/"+n);
            assertEquals(4,bank.extra("ef",n,lang).orElseThrow().options().size());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("ef",n,lang,h).orElseThrow().isBlank());
            assertTrue(bank.checkTransfer("ef",n,lang,transfer.get(n-41)).orElseThrow().correct(),"ef/"+n);
            assertFalse(bank.checkTransfer("ef",n,lang,"wrong answer").orElseThrow().correct());
        }
    }
    @Test void englishFoundationR71A(){
        var bank=new QuestionBank(new ObjectMapper());
        var primary=java.util.List.of("This","There are","much","arrives","themselves","repaired","would be living","whether");
        var transfer=java.util.List.of("These","There is","much","ends","themselves","shortened","would be","whether");
        for(String lang:new String[]{"ru","kk","en"})for(int n=53;n<=60;n++){
            assertTrue(bank.check("ef",n,lang,primary.get(n-53)).correct(),"ef/"+n);
            assertEquals(4,bank.extra("ef",n,lang).orElseThrow().options().size());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("ef",n,lang,h).orElseThrow().isBlank());
            assertTrue(bank.checkTransfer("ef",n,lang,transfer.get(n-53)).orElseThrow().correct(),"ef/"+n);
            assertFalse(bank.checkTransfer("ef",n,lang,"wrong answer").orElseThrow().correct());
        }
    }
    @Test void advancedAbsoluteValueProgressiveHints(){
        var bank=new QuestionBank(new ObjectMapper());
        for(String lang:new String[]{"ru","kk","en"})for(int n=1;n<=20;n++){
            assertTrue(bank.extra("dv",n,lang).isPresent());
            for(int depth=1;depth<=3;depth++)assertFalse(bank.progressiveHint("dv",n,lang,depth).orElseThrow().isBlank(),"dv/"+n);
        }
    }
    @Test void mixedGeometryFinalClosureR72A5(){
        var bank=new QuestionBank(new ObjectMapper());
        var keys=java.util.List.of("6","65","105","15","15","200","16","8/17","62","2");
        for(String lang:new String[]{"ru","kk","en"})for(int n=71;n<=80;n++){
            assertTrue(bank.checkTransfer("mm",n,lang,keys.get(n-71)).orElseThrow().correct(),"mm/"+n);
            assertFalse(bank.checkTransfer("mm",n,lang,"wrong answer").orElseThrow().correct());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("mm",n,lang,h).orElseThrow().isBlank());
            if(n==76||n==79||n==80)assertEquals(4,bank.extra("mm",n,lang).orElseThrow().options().size());
        }
    }
    @Test void timedMathModuleOneFinalClosure(){
        var bank=new QuestionBank(new ObjectMapper());
        var keys=java.util.List.of("29","13","81","22","18","18","A");
        for(String lang:new String[]{"ru","kk","en"})for(int n=16;n<=22;n++){
            assertTrue(bank.checkTransfer("tm",n,lang,keys.get(n-16)).orElseThrow().correct(),"tm/"+n);
            assertFalse(bank.checkTransfer("tm",n,lang,"wrong answer").orElseThrow().correct());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("tm",n,lang,h).orElseThrow().isBlank());
            if(n==17||n==18||n==20||n==22)assertEquals(4,bank.extra("tm",n,lang).orElseThrow().options().size());
        }
    }
    @Test void timedMathModuleTwoFinalClosure(){
        var bank=new QuestionBank(new ObjectMapper());
        var keys=java.util.List.of("-7","9","4","10","45","7/2","4","4","78","3/28","2","-5","15","10","3","5/13");
        for(String lang:new String[]{"ru","kk","en"})for(int n=29;n<=44;n++){
            assertTrue(bank.checkTransfer("tm",n,lang,keys.get(n-29)).orElseThrow().correct(),"tm/"+n);
            assertFalse(bank.checkTransfer("tm",n,lang,"wrong answer").orElseThrow().correct());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("tm",n,lang,h).orElseThrow().isBlank());
            if(java.util.Set.of(29,32,33,36,39,42,43,44).contains(n))
                assertEquals(4,bank.extra("tm",n,lang).orElseThrow().options().size());
        }
    }
    @Test void satMathAlgebraFinalClosureR72C2(){
        var bank=new QuestionBank(new ObjectMapper());
        var keys=java.util.List.of("-6","4","7","10","5","2","4");
        for(String lang:new String[]{"ru","kk","en"})for(int n=15;n<=21;n++){
            assertTrue(bank.checkTransfer("sm",n,lang,keys.get(n-15)).orElseThrow().correct(),"sm/"+n);
            assertFalse(bank.checkTransfer("sm",n,lang,"wrong answer").orElseThrow().correct());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("sm",n,lang,h).orElseThrow().isBlank());
        }
    }
    @Test void satMathAdvancedQuadraticsR72C3(){
        var bank=new QuestionBank(new ObjectMapper());
        var keys=java.util.List.of("5","17","-11","16","6","-7","5","17");
        for(String lang:new String[]{"ru","kk","en"})for(int n=22;n<=29;n++){
            assertTrue(bank.checkTransfer("sm",n,lang,keys.get(n-22)).orElseThrow().correct(),"sm/"+n);
            assertFalse(bank.checkTransfer("sm",n,lang,"wrong answer").orElseThrow().correct());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("sm",n,lang,h).orElseThrow().isBlank());
        }
    }
    @Test void satMathAdvancedCoreR72C3(){
        var bank=new QuestionBank(new ObjectMapper());
        var keys=java.util.Map.ofEntries(java.util.Map.entry(30,"3"),java.util.Map.entry(31,"8"),java.util.Map.entry(32,"16"),java.util.Map.entry(33,"4"),java.util.Map.entry(34,"13"),java.util.Map.entry(35,"4"),java.util.Map.entry(36,"20"));
        for(String lang:new String[]{"ru","kk","en"})for(var entry:keys.entrySet()){
            int n=entry.getKey();
            assertTrue(bank.checkTransfer("sm",n,lang,entry.getValue()).orElseThrow().correct(),"sm/"+n);
            assertFalse(bank.checkTransfer("sm",n,lang,"wrong answer").orElseThrow().correct());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("sm",n,lang,h).orElseThrow().isBlank());
        }
    }
    @Test void satMathAdvancedAndDataClosureR72C4(){
        var bank=new QuestionBank(new ObjectMapper());
        java.util.Map<Integer,String> keys=java.util.Map.ofEntries(java.util.Map.entry(38,"-4/3"),java.util.Map.entry(39,"9"),java.util.Map.entry(40,"5"),java.util.Map.entry(41,"1"),java.util.Map.entry(42,"9"),java.util.Map.entry(43,"18"),java.util.Map.entry(44,"10"),java.util.Map.entry(45,"19"),java.util.Map.entry(46,"0"),java.util.Map.entry(47,"-3"),java.util.Map.entry(48,"2/5"),java.util.Map.entry(49,"270"),java.util.Map.entry(50,"66"),java.util.Map.entry(51,"29"));
        for(String lang:new String[]{"ru","kk","en"}){
            for(var entry:keys.entrySet()){
                int n=entry.getKey();
                assertTrue(bank.checkTransfer("sm",n,lang,entry.getValue()).orElseThrow().correct(),"sm/"+n);
                assertFalse(bank.checkTransfer("sm",n,lang,"wrong answer").orElseThrow().correct());
                for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("sm",n,lang,h).orElseThrow().isBlank());
            }
            for(int n:new int[]{14,37})for(int h=1;h<=3;h++)
                assertFalse(bank.progressiveHint("sm",n,lang,h).orElseThrow().isBlank());
        }
    }
    @Test void satMathFinalClosureR72C5(){
        var bank=new QuestionBank(new ObjectMapper());
        var keys=java.util.Map.ofEntries(java.util.Map.entry(52,"75"),java.util.Map.entry(53,"14"),java.util.Map.entry(54,"24"),java.util.Map.entry(55,"7/25"),java.util.Map.entry(56,"16"),java.util.Map.entry(57,"18"),java.util.Map.entry(58,"175"),java.util.Map.entry(59,"8/27"),java.util.Map.entry(60,"3"));
        for(String lang:new String[]{"ru","kk","en"}){
            for(int n=1;n<=60;n++){
                assertTrue(bank.extra("sm",n,lang).isPresent(),"sm/"+n);
                for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("sm",n,lang,h).orElseThrow().isBlank(),"sm/"+n);
            }
            for(var entry:keys.entrySet()){
                assertTrue(bank.checkTransfer("sm",entry.getKey(),lang,entry.getValue()).orElseThrow().correct());
                assertFalse(bank.checkTransfer("sm",entry.getKey(),lang,"wrong answer").orElseThrow().correct());
            }
        }
    }
    @Test void englishExpansionR71B(){
        var bank=new QuestionBank(new ObjectMapper());
        var primary=java.util.List.of("boy's","between","they are","too","as long as","Did she write the email?","be checked","not to open","yet","will have completed","should employees send","Despite");
        var transfers=java.util.List.of("girl's","between","it is","too","as as","buy","be inspected","not to","yet","will have finished","should you reveal","Despite");
        for(String lang:new String[]{"ru","kk","en"})for(int n=61;n<=72;n++){
            assertTrue(bank.check("ef",n,lang,primary.get(n-61)).correct(),"ef/"+n);
            assertEquals(4,bank.extra("ef",n,lang).orElseThrow().options().size());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("ef",n,lang,h).orElseThrow().isBlank());
            assertTrue(bank.checkTransfer("ef",n,lang,transfers.get(n-61)).orElseThrow().correct(),"ef/"+n);
            assertFalse(bank.checkTransfer("ef",n,lang,"wrong answer").orElseThrow().correct());
        }
    }
    @Test void percentagesIndividualHintsR73E(){
        var bank=new QuestionBank(new ObjectMapper());
        for(String lang:new String[]{"ru","kk","en"})for(int n:new int[]{41,42,43,44,45,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60}){
            var distinct=new java.util.HashSet<String>();
            for(int h=1;h<=3;h++)assertTrue(distinct.add(bank.progressiveHint("dp",n,lang,h).orElseThrow()),"dp/"+n);
            assertEquals(3,distinct.size());
            assertTrue(distinct.stream().noneMatch(String::isBlank));
        }
    }
    @Test void englishMemoryAnchorsR71M(){
        var bank=new QuestionBank(new ObjectMapper());
        for(String lang:new String[]{"ru","kk","en"}){
            for(String bankId:new String[]{"ef","rw"}){
                int count=bankId.equals("ef")?132:120;
                for(int n=1;n<=count;n++){
                    var e=bank.extra(bankId,n,lang).orElseThrow();
                    String context=bankId+"/"+n+"/"+lang;
                    assertFalse(e.mnemonic().isBlank(),context);
                    assertFalse(e.recallPrompt().isBlank(),context);
                    assertNotEquals(e.mnemonic(),e.recallPrompt(),context);
                    for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint(bankId,n,lang,h).orElseThrow().isBlank(),context+"/"+h);
                }
            }
        }
    }
    @Test void englishExpansionMemoryR71D(){
        var bank=new QuestionBank(new ObjectMapper());
        var primary=java.util.List.of("They are my neighbors.","an","did not buy","earlier","learning","where","Having completed","However");
        var transfer=java.util.List.of("are","an","did not watch","earlier","arriving","where","Having checked","However");
        for(String lang:new String[]{"ru","kk","en"})for(int n=77;n<=84;n++){
            assertTrue(bank.check("ef",n,lang,primary.get(n-77)).correct());
            var e=bank.extra("ef",n,lang).orElseThrow();
            assertEquals(4,e.options().size());assertFalse(e.mnemonic().isBlank());assertFalse(e.recallPrompt().isBlank());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("ef",n,lang,h).orElseThrow().isBlank());
            assertTrue(bank.checkTransfer("ef",n,lang,transfer.get(n-77)).orElseThrow().correct());
            assertFalse(bank.checkTransfer("ef",n,lang,"wrong answer").orElseThrow().correct());
        }
    }
    @Test void readingWritingMemoryR71E(){
        var bank=new QuestionBank(new ObjectMapper());
        var keys=java.util.List.of("A","condense","Consequently",":");
        for(String lang:new String[]{"ru","kk","en"}){
            for(int n:new int[]{1,2,3,4,61,62,63,64}){
                var e=bank.extra("rw",n,lang).orElseThrow();
                assertFalse(e.mnemonic().isBlank());assertFalse(e.recallPrompt().isBlank());
                for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("rw",n,lang,h).orElseThrow().isBlank());
            }
            for(int n=61;n<=64;n++)assertTrue(bank.checkTransfer("rw",n,lang,keys.get(n-61)).orElseThrow().correct());
        }
    }
    @Test void englishExpansionReleaseR2(){
        var bank=new QuestionBank(new ObjectMapper());
        var primary=java.util.List.of("any","to","mustn't","to have been destroyed");
        var transfer=java.util.List.of("any","to","mustn't","to have been lost");
        for(String lang:new String[]{"ru","kk","en"})for(int n=85;n<=88;n++){
            assertTrue(bank.check("ef",n,lang,primary.get(n-85)).correct(),"ef/"+n);
            var e=bank.extra("ef",n,lang).orElseThrow();
            assertEquals(4,e.options().size());assertFalse(e.mnemonic().isBlank());assertFalse(e.recallPrompt().isBlank());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("ef",n,lang,h).orElseThrow().isBlank());
            assertTrue(bank.checkTransfer("ef",n,lang,transfer.get(n-85)).orElseThrow().correct(),"ef/"+n);
            assertFalse(bank.checkTransfer("ef",n,lang,"wrong answer").orElseThrow().correct());
        }
    }
    @Test void englishLargeBatchMemoryR71E2(){
        var bank=new QuestionBank(new ObjectMapper());
        var primary=java.util.List.of("mine","Where","boxes","third","by","clearly","found","few","It is going to rain.","had to","texting","doesn't it","have already been repaired","to reach","Neither charger worked.","Had the alarm sounded earlier, we would have left sooner.","I needn't have paid.","which","What","did the new process lower");
        var transfer=java.util.List.of("hers","Where","foxes","second","by","politely","found","few","is going to","had to","drinking","doesn't it","has been painted","to study","Neither","Had","needn't have","which","What","did she write");
        for(String lang:new String[]{"ru","kk","en"})for(int n=89;n<=108;n++){
            assertTrue(bank.check("ef",n,lang,primary.get(n-89)).correct(),"ef/"+n);
            var e=bank.extra("ef",n,lang).orElseThrow();
            assertEquals(4,e.options().size());assertFalse(e.mnemonic().isBlank());assertFalse(e.recallPrompt().isBlank());
            for(int h=1;h<=3;h++)assertFalse(bank.progressiveHint("ef",n,lang,h).orElseThrow().isBlank());
            assertTrue(bank.checkTransfer("ef",n,lang,transfer.get(n-89)).orElseThrow().correct());
            assertFalse(bank.checkTransfer("ef",n,lang,"wrong answer").orElseThrow().correct());
        }
    }
    @Test void readingWritingReleaseR2E20(){
        var bank=new QuestionBank(new ObjectMapper());
        var primary=java.util.List.of("The garden developed social benefits in addition to producing food.","Afternoon conditions were associated with more frequent wilting on hot days.","Wool performed best among the three samples in this test.","The new labels were associated with improved reported understanding without longer visits.","It considered practical long-term factors as well as filtration performance.","subtle","It presents a discovery requiring revision of an earlier representation.","By agreeing with the idea while adding conditions for effective seating.","tentative","To illustrate an economic use of materials carried by postal services.","However","The project chose native plants, which generally require less supplemental watering than many nonnative plants.","As a result","During equal-length surveys, Lina recorded seven more bird species in Park B than in Park A.","Moreover","is",";","the researchers","which","strengthen");
        var transfer=java.util.List.of("A","A","Y","A","A","subtle","A","A","tentative","A","However","A","As a result","3","Moreover","is",";","the technician","which","label");
        for(String lang:new String[]{"ru","kk","en"})for(int n=65;n<=84;n++){
            assertTrue(bank.check("rw",n,lang,primary.get(n-65)).correct(),"rw/"+n);
            var e=bank.extra("rw",n,lang).orElseThrow();
            assertEquals(4,e.options().size());
            assertFalse(e.mnemonic().isBlank());assertFalse(e.recallPrompt().isBlank());
            for(int depth=1;depth<=3;depth++)assertFalse(bank.progressiveHint("rw",n,lang,depth).orElseThrow().isBlank());
            assertTrue(bank.checkTransfer("rw",n,lang,transfer.get(n-65)).orElseThrow().correct(),"rw/"+n);
            assertFalse(bank.checkTransfer("rw",n,lang,"wrong answer").orElseThrow().correct());
        }
    }
    @Test void readingWritingReleaseR2E4(){
        var bank=new QuestionBank(new ObjectMapper());
        var primary=java.util.List.of("With viewing distance, lighting, and search time held constant, observers spotted fewer models on pale rocks than on dark rocks.","The commission required a departure from her usual working process.","The share stayed at 20% in each month, so the claim is not supported.","The courtyard's flexible design accommodated uses beyond its original purpose.","Distributed practice was associated with better average delayed recall in this trial.","frugal","refine","It introduces a counterexample to the assumption in the first sentence.","By accepting the benefit of shade while suggesting a context-dependent alternative.","mixed","Consequently","Residents contributed recycled ceramic pieces for Mira's mural.","For example","Model Y is lighter than X but has a shorter battery life under the same test conditions.","Finally","is",":","had finished",",","that");
        var transfer=java.util.List.of("A","A","25","A","A","frugal","refine","A","A","mixed","Consequently","A","For example","A","Finally","is",":","had prepared",",","that");
        for(String lang:new String[]{"ru","kk","en"})for(int n=85;n<=104;n++){
            assertTrue(bank.check("rw",n,lang,primary.get(n-85)).correct(),"rw/"+n);
            var e=bank.extra("rw",n,lang).orElseThrow();
            assertEquals(4,e.options().size());
            assertFalse(e.mnemonic().isBlank());assertFalse(e.recallPrompt().isBlank());
            for(int depth=1;depth<=3;depth++)assertFalse(bank.progressiveHint("rw",n,lang,depth).orElseThrow().isBlank());
            assertTrue(bank.checkTransfer("rw",n,lang,transfer.get(n-85)).orElseThrow().correct(),"rw/"+n);
            assertFalse(bank.checkTransfer("rw",n,lang,"wrong answer").orElseThrow().correct());
        }
    }
    @Test void readingWritingReleaseR2E4B(){
        var bank=new QuestionBank(new ObjectMapper());
        var primary=java.util.List.of("The clockmaker says, 'My grandfather taught me to repair it; no price can replace that memory.'","The claim is supported because (48−30)/48 = 0.375.","The shared error is consistent with a common source, though it does not establish the exact copying history.","The class adopted an efficiency measure that accounts for both strength and material use.","restrict","To connect an abstract principle to a familiar experience before presenting an experiment.","They disagree about whether the unresolved ending is a strength or a weakness.","custody","The detection rate at 10°C was seven percentage points higher than at 30°C.","Instead","Lake Atlas has a larger surface area than Lake Orin, yet Orin is deeper on average.","however","architects'",",","reach",";");
        var transfer=java.util.List.of("A","25","A","A","restricts","A","A","custody","8","Instead","A","however","dancers'",",","work",";");
        for(String lang:new String[]{"ru","kk","en"})for(int n=105;n<=120;n++){
            assertTrue(bank.check("rw",n,lang,primary.get(n-105)).correct(),"rw/"+n);
            var e=bank.extra("rw",n,lang).orElseThrow();
            assertEquals(4,e.options().size());
            assertFalse(e.mnemonic().isBlank());assertFalse(e.recallPrompt().isBlank());
            for(int depth=1;depth<=3;depth++)assertFalse(bank.progressiveHint("rw",n,lang,depth).orElseThrow().isBlank());
            assertTrue(bank.checkTransfer("rw",n,lang,transfer.get(n-105)).orElseThrow().correct(),"rw/"+n);
            assertFalse(bank.checkTransfer("rw",n,lang,"wrong answer").orElseThrow().correct());
        }
    }
    @Test void transferUsesSeparateAnswer(){
        var bank=new QuestionBank(new ObjectMapper());
        assertTrue(bank.checkTransfer("fm",1,"en","5/6").orElseThrow().correct());
        assertFalse(bank.checkTransfer("fm",1,"en","7/8").orElseThrow().correct());
    }
}
