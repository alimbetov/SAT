package kz.knowledgeacademy;

import java.net.*;
import java.net.http.*;
import java.nio.charset.StandardCharsets;
import java.util.regex.*;
import java.util.concurrent.*;
import kz.knowledgeacademy.bank.QuestionBank;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import static org.junit.jupiter.api.Assertions.*;

@SpringBootTest(webEnvironment=SpringBootTest.WebEnvironment.RANDOM_PORT)
class MvcIntegrationTest {
    @LocalServerPort int port;
    @Autowired QuestionBank bank;
    private HttpClient browser(){return HttpClient.newBuilder().cookieHandler(new CookieManager(null,CookiePolicy.ACCEPT_ALL)).followRedirects(HttpClient.Redirect.NEVER).build();}
    private URI uri(String path){return URI.create("http://127.0.0.1:"+port+path);}
    private HttpResponse<String> get(HttpClient c,String path) throws Exception {
        return c.send(HttpRequest.newBuilder(uri(path)).GET().build(),HttpResponse.BodyHandlers.ofString());
    }
    private String field(String html,String name){
        var m=Pattern.compile("name=\""+name+"\"[^>]*value=\"([^\"]+)\"").matcher(html);
        assertTrue(m.find(),"Missing "+name);return m.group(1);
    }
    private String form(String html,String answer){return "answer="+URLEncoder.encode(answer,StandardCharsets.UTF_8)+"&csrf="+field(html,"csrf")+"&submission="+field(html,"submission");}
    private HttpResponse<String> post(HttpClient c,String path,String body) throws Exception {
        return c.send(HttpRequest.newBuilder(uri(path)).header("Content-Type","application/x-www-form-urlencoded").POST(HttpRequest.BodyPublishers.ofString(body)).build(),HttpResponse.BodyHandlers.ofString());
    }
    private String redirect(HttpResponse<String> r){assertEquals(303,r.statusCode());return r.headers().firstValue("location").orElseThrow();}
    private String path(String location){URI u=URI.create(location);return u.getRawPath()+(u.getRawQuery()==null?"":"?"+u.getRawQuery());}
    @Test void designMemoryCardsArePostAnswerOnly() throws Exception {
        for(String lang:new String[]{"ru","kk","en"}){
            var c=browser();String route="/learn/ef/7?lang="+lang;
            var before=get(c,route);assertEquals(200,before.statusCode());
            assertTrue(before.body().contains("id=\"lessonPath\""));
            assertFalse(before.body().contains("id=\"memoryAnchor\""));
            assertFalse(before.body().contains("id=\"recallDraft\""));
            var answer=bank.question("ef",7,lang).options().stream().filter(o->bank.check("ef",7,lang,o.value()).correct()).findFirst().orElseThrow().value();
            var after=get(c,path(redirect(post(c,route,form(before.body(),answer)))));
            assertEquals(200,after.statusCode());
            assertTrue(after.body().contains("id=\"memoryAnchor\""));
            assertTrue(after.body().contains("data-question=\"R13-EF-007\""));
            assertTrue(after.body().contains("id=\"recallDraft\""));
            assertTrue(after.body().contains("memory-studio.js"));
        }
    }
    @Test void serverRecallDraftOwnershipAndNoScoringSideEffects() throws Exception {
        var a=browser();var b=browser();String route="/learn/ef/96?lang=en";
        var before=get(a,route);assertFalse(before.body().contains("id=\"recallForm\""));
        String result=path(redirect(post(a,route,form(before.body(),"few"))));
        var page=get(a,result);
        String parent=field(page.body(),"parent");
        String csrf=field(page.body(),"csrf");
        String api="/learn/ef/96/recall?lang=en";
        String payload="action=save&draft=private%20recall&parent="+parent+"&csrf="+csrf;
        String priorHistory=get(a,"/history?lang=en").body();
        assertEquals(403,post(a,api,payload.replace("csrf="+csrf,"csrf=invalid")).statusCode());
        var other=get(b,route);
        assertEquals(404,post(b,api,payload.replace("csrf="+csrf,"csrf="+field(other.body(),"csrf"))).statusCode());
        assertEquals(404,post(a,"/learn/ef/99/recall?lang=en",payload).statusCode());
        assertEquals(400,post(a,api,payload.replace("private%20recall","x".repeat(2001))).statusCode());
        assertEquals(303,post(a,api,payload).statusCode());
        assertEquals(303,post(a,api,payload).statusCode());
        assertTrue(get(a,result).body().contains("private recall"));
        assertFalse(get(a,result.replace("lang=en","lang=kk")).body().contains("private recall"));
        assertFalse(get(b,"/memory?lang=en").body().contains(parent));
        assertTrue(get(a,"/memory?lang=en").body().contains(parent));
        assertFalse(get(a,route).body().contains("private recall"));
        assertEquals(303,post(a,api,payload.replace("action=save","action=delete")).statusCode());
        assertEquals(303,post(a,api,payload.replace("action=save","action=delete")).statusCode());
        assertFalse(get(a,result).body().contains("private recall"));
        assertFalse(get(a,"/memory?lang=en").body().contains(parent));
        assertTrue(priorHistory.contains("id=\"attemptCount\">1"));
        assertTrue(get(a,"/history?lang=en").body().contains("id=\"attemptCount\">1"));
    }
    @Test void galaxyRoutesArePrivateAndFiltered() throws Exception {
        var a=browser();var b=browser();
        var initial=get(a,"/galaxy?lang=en&subject=math");
        assertEquals(200,initial.statusCode());
        assertEquals("no-store",initial.headers().firstValue("cache-control").orElseThrow());
        assertTrue(initial.body().contains("data-route=\"math\""));
        assertFalse(initial.body().contains("data-route=\"cs\""));
        assertEquals(400,get(a,"/galaxy?subject=unknown").statusCode());
        String route="/learn/fm/1?lang=en";var before=get(a,route);
        redirect(post(a,route,form(before.body(),"7/8")));
        assertTrue(get(a,"/galaxy?lang=en&subject=math").body().contains("Independent correct: 1/1"));
        assertFalse(get(b,"/galaxy?lang=en&subject=math").body().contains("Independent correct: 1/1"));
    }
    @Test void allBanksLoadAndRender() throws Exception {
        var c=browser();assertEquals(14,bank.banks().size());assertEquals(1301,bank.total());
        assertEquals(200,get(c,"/").statusCode());
        for(var b:bank.banks())assertEquals(200,get(c,"/learn/"+b.id()+"/1?lang=ru").statusCode(),b.id());
    }
    @Test void serverChecksFractionAndDoesNotRenderResultBeforeSubmission() throws Exception {
        var c=browser();var before=get(c,"/learn/fm/1?lang=en");
        assertEquals(200,before.statusCode());assertFalse(before.body().contains("id=\"result\""));assertFalse(before.body().contains("7/8"));
        var result=get(c,path(redirect(post(c,"/learn/fm/1?lang=en",form(before.body(),"0.875")))));
        assertEquals(200,result.statusCode());assertTrue(result.body().contains("Correct"));assertTrue(result.body().contains("7/8"));
        assertFalse(bank.check("fm",1,"en","0").correct());
    }
    @Test void profileChoiceOrderPreservesValuesAndRationales() throws Exception {
        var pilot=java.util.Map.of(
            "de",java.util.List.of(31,32,33,34,35,36,37,38,39,40,41,43,44,45,47,48,49,50,51,52,53,54,55,57,58,59,60,61,62,63,64,65,66,67,68,69,70,71,72,73,74,75,76,77,78,79,80),
            "pi",java.util.List.of(16,17,18,19,20,21,22,23,24,25),
            "dp",java.util.List.of(2,3,4,5,6,7,8,9,10,11,12,13,14,16,17,18,19,20,21,22,27,28,29,30,34,36,37,61,62,67,69,74,79,80,101,102,105,106,107,108,109,110,111,112,114,115,116,117,118,119,120,121,122,124,126,127,128,129,131,133,134,135,136,137,138,139,140));
        assertEquals(124,pilot.values().stream().mapToInt(java.util.List::size).sum());
        for(var entry:pilot.entrySet())for(int n:entry.getValue()){
            String code=entry.getKey();
            var original=bank.question(code,n,"en").options();
            var orders=new java.util.HashSet<java.util.List<String>>();
            for(int profile=0;profile<20;profile++){
                String seed=java.util.UUID.nameUUIDFromBytes(("test-profile-"+profile).getBytes(StandardCharsets.UTF_8)).toString();
                var shuffled=bank.question(code,n,"en",seed).options();
                var values=shuffled.stream().map(QuestionBank.Option::value).toList();
                orders.add(values);
                assertEquals(new java.util.HashSet<>(original),new java.util.HashSet<>(shuffled));
                for(String lang:new String[]{"ru","kk","en"}){
                    var displayed=bank.question(code,n,lang,seed).options();
                    assertEquals(values,displayed.stream().map(QuestionBank.Option::value).toList());
                    var localized=bank.question(code,n,lang).options();
                    var rationale=bank.extra(code,n,lang,seed).orElseThrow().options();
                    for(int pos=0;pos<displayed.size();pos++){
                        var opt=displayed.get(pos);
                        assertTrue(localized.contains(opt));
                        assertEquals((char)('A'+pos)+". "+opt.label(),rationale.get(pos).choice());
                        assertEquals(bank.choiceRationale(code,n,lang,opt.value()).orElseThrow(),rationale.get(pos).explanation());
                    }
                }
            }
            assertTrue(orders.size()>1,code+"/"+n);
        }
        var c=browser();String route="/learn/de/36?lang=en";
        var before=get(c,route);assertEquals(200,before.statusCode());
        var result=get(c,path(redirect(post(c,route,form(before.body(),"must")))));
        assertEquals(200,result.statusCode());assertTrue(result.body().contains("Correct"));
        assertTrue(bank.check("de",36,"en","must").correct());
    }
    @Test void choicesAndInvalidRequests() throws Exception {
        var c=browser();assertTrue(bank.check("ef",1,"ru","an").correct());
        String page=get(c,"/learn/ef/1").body();
        assertEquals(400,post(c,"/learn/ef/1",form(page,"arbitrary")).statusCode());
        assertEquals(403,post(c,"/learn/ef/1",form(page,"an").replaceFirst("csrf=[^&]+","csrf=bad")).statusCode());
        assertEquals(404,get(c,"/learn/unknown/1").statusCode());assertEquals(404,get(c,"/learn/fm/999").statusCode());
        assertEquals(400,get(c,"/learn/fm/1?lang=unknown").statusCode());assertEquals(404,get(c,"/question-bank/r13_1_math_foundation.json").statusCode());
    }
    @Test void personalHistoryFirstScoreAndIdempotency() throws Exception {
        var a=browser();var b=browser();String route="/learn/fm/1?lang=en";
        String initial=get(a,route).body();String body=form(initial,"0");
        String result=path(redirect(post(a,route,body)));
        assertEquals(result,path(redirect(post(a,route,body))));
        assertEquals(409,post(a,route,form(initial,"7/8")).statusCode());
        assertEquals(404,get(b,result).statusCode());
        String retry=get(a,route).body();redirect(post(a,route,form(retry,"7/8")));
        String history=get(a,"/history?lang=en").body();
        assertTrue(history.contains("id=\"attemptCount\">2"));
        assertTrue(history.contains("id=\"firstScore\">0/1"));
        assertTrue(get(b,"/history?lang=en").body().contains("id=\"attemptCount\">0"));
        assertTrue(get(a,result).body().contains("Compare your answer"));
    }
    @Test void extraTransferOwnerScopeAndSeparateScore() throws Exception {
        var a=browser();var b=browser();String route="/learn/fm/1?lang=en";
        var before=get(a,route);
        assertFalse(before.body().contains("id=\"extraLesson\""));
        String parent=path(redirect(post(a,route,form(before.body(),"7/8"))));
        var lesson=get(a,parent);
        assertEquals(200,lesson.statusCode());
        assertTrue(lesson.body().contains("id=\"extraLesson\""));
        assertTrue(lesson.body().contains("id=\"transferForm\""));
        assertFalse(lesson.body().contains("id=\"transferResult\""));
        String transfer="/learn/fm/1/transfer?lang=en";
        String body="answer=5%2F6&csrf="+field(lesson.body(),"csrf")+"&parent="+field(lesson.body(),"parent");
        String otherPage=get(b,route).body();
        assertEquals(404,post(b,transfer,body.replaceFirst("csrf=[^&]+","csrf="+field(otherPage,"csrf"))).statusCode());
        var posted=post(a,transfer,body);
        assertEquals(303,posted.statusCode());
        assertEquals(303,post(a,transfer,body).statusCode());
        assertEquals(409,post(a,transfer,body.replace("5%2F6","0")).statusCode());
        var result=get(a,parent);
        assertTrue(result.body().contains("id=\"transferResult\""));
        assertTrue(result.body().contains("5/6"));
        assertTrue(get(a,"/history?lang=en").body().contains("id=\"attemptCount\">1"));
        assertTrue(get(a,"/history?lang=en").body().contains("id=\"firstScore\">1/1"));
    }
    @Test void tutorHintsPersistAndAreRecordedServerSide() throws Exception {
        var a=browser();var b=browser();String route="/learn/fm/1?lang=en";
        String page=get(a,route).body(),csrf=field(page,"csrf");
        String hint="/learn/fm/1/hint?lang=en";
        assertEquals(400,post(a,hint,"depth=3&csrf="+csrf).statusCode());
        assertEquals(403,post(a,hint,"depth=1&csrf=bad").statusCode());
        assertEquals(200,post(a,hint,"depth=1&csrf="+csrf).statusCode());
        assertTrue(post(a,hint,"depth=2&csrf="+csrf).body().contains("Authored hint"));
        String reload=get(a,route).body();
        assertTrue(reload.contains("data-depth=\"2\""));
        assertTrue(get(b,route).body().contains("data-depth=\"0\""));
        String result=path(redirect(post(a,route,form(reload,"0"))));
        String resultHtml=get(a,result).body();
        assertTrue(resultHtml.contains("data-assistance=\"2\""));
        assertTrue(resultHtml.contains("Assisted attempt"));
        assertTrue(get(a,result).body().contains("exact cause"));
        assertTrue(get(a,route).body().contains("data-depth=\"0\""));
        String modePage=get(a,route).body();
        assertEquals(303,post(a,"/learn/fm/1/tutor-mode?lang=en","mode=junior&csrf="+field(modePage,"csrf")).statusCode());
        assertTrue(post(a,hint,"depth=1&csrf="+csrf).body().contains("Draw a sketch"));
    }
    @Test void guidedSolutionRequiresCsrfAndRecordsH4WithoutSubmission() throws Exception {
        var a=browser();var b=browser();String route="/learn/fm/1?lang=en";
        String page=get(a,route).body(),csrf=field(page,"csrf"),solution="/learn/fm/1/solution?lang=en";
        assertFalse(page.contains("7/8"));
        assertEquals(403,post(a,solution,"csrf=bad").statusCode());
        var disclosed=post(a,solution,"csrf="+csrf);
        assertEquals(200,disclosed.statusCode());assertTrue(disclosed.body().contains("7/8"));
        assertTrue(get(a,route).body().contains("data-depth=\"4\""));
        assertTrue(get(b,route).body().contains("data-depth=\"0\""));
        assertTrue(get(a,"/history?lang=en").body().contains("id=\"attemptCount\">0"));
        String result=path(redirect(post(a,route,form(get(a,route).body(),"7/8"))));
        String resultHtml=get(a,result).body();
        assertTrue(resultHtml.contains("data-assistance=\"4\""));
        assertTrue(resultHtml.contains("Assisted attempt"));
        assertTrue(get(a,route).body().contains("data-depth=\"0\""));
    }
    @Test void knowledgeMapIsRenderedAndOwnerScoped() throws Exception {
        var a=browser();var b=browser();String route="/learn/fm/1?lang=en";
        redirect(post(a,route,form(get(a,route).body(),"7/8")));
        var map=get(a,"/knowledge?lang=en");assertEquals(200,map.statusCode());
        assertTrue(map.body().contains("id=\"skillMap\""));assertTrue(map.body().contains("1 / 1"));
        var other=get(b,"/knowledge?lang=en");assertEquals(200,other.statusCode());
        assertFalse(other.body().contains(">1 / 1<"));
    }
    @Test void gamificationMissionAndReviewArePersonal() throws Exception {
        var a=browser();var b=browser();String route="/learn/fm/1?lang=en";
        String page=get(a,route).body();
        String body=form(page,"0");redirect(post(a,route,body));redirect(post(a,route,body));
        redirect(post(a,route,form(get(a,route).body(),"7/8")));
        var home=get(a,"/?lang=en");assertEquals(200,home.statusCode());assertTrue(home.body().contains("id=\"xpValue\">5 XP"));
        assertTrue(home.body().contains("id=\"missionCount\">1/5"));
        assertEquals(303,post(a,"/mission?lang=en","goal=10&csrf="+field(home.body(),"csrf")).statusCode());
        assertEquals(400,post(a,"/mission?lang=en","goal=999&csrf="+field(home.body(),"csrf")).statusCode());
        assertTrue(get(a,"/?lang=en").body().contains("id=\"missionCount\">1/10"));
        assertTrue(get(b,"/?lang=en").body().contains("id=\"xpValue\">0 XP"));
        assertTrue(get(a,"/review?lang=en").body().contains("id=\"dueCount\">0"));
    }
    @Test void reserveExposureReplayAndOwnerIsolation() throws Exception {
        var a=browser();var b=browser();
        String home=get(a,"/assessment?lang=en").body();
        String start="subject=math&csrf="+field(home,"csrf");
        String issued=path(redirect(post(a,"/assessment/start?lang=en",start)));
        assertEquals(issued,path(redirect(post(a,"/assessment/start?lang=en",start))));
        assertEquals(404,get(b,issued).statusCode());
        var page=get(a,issued);assertEquals(200,page.statusCode());assertFalse(page.body().contains("31/45"));
        String answer="answer=31%2F45&csrf="+field(page.body(),"csrf");
        redirect(post(a,issued,answer));redirect(post(a,issued,answer));
        assertEquals(409,post(a,issued,answer.replace("31%2F45","0")).statusCode());
        assertTrue(get(a,issued).body().contains("id=\"reserveResult\""));
        assertNotEquals(issued,path(redirect(post(a,"/assessment/start?lang=en",start))));
        assertTrue(get(a,"/history?lang=en").body().contains("id=\"attemptCount\">0"));
        assertEquals(404,get(a,"/reserve/reserve-r1.json").statusCode());
    }
    @Test void reserveRejectsForeignWritesAndInvalidInput() throws Exception {
        var a=browser();var b=browser();
        String ca=field(get(a,"/assessment?lang=en").body(),"csrf");
        String cb=field(get(b,"/assessment?lang=en").body(),"csrf");
        assertEquals(400,post(a,"/assessment/start?lang=en","subject=other&csrf="+ca).statusCode());
        assertEquals(403,post(a,"/assessment/start?lang=en","subject=math&csrf=bad").statusCode());
        assertEquals(400,get(a,"/assessment?lang=xx").statusCode());
        String issued=path(redirect(post(a,"/assessment/start?lang=en","subject=math&csrf="+ca)));
        assertEquals(404,post(b,issued,"answer=31%2F45&csrf="+cb).statusCode());
        assertEquals(403,post(a,issued,"answer=31%2F45&csrf=bad").statusCode());
        assertEquals(400,post(a,issued,"answer=%20&csrf="+ca).statusCode());
        assertEquals(400,post(a,issued,"answer="+"1".repeat(2001)+"&csrf="+ca).statusCode());
        assertTrue(get(a,issued).body().contains("id=\"reserveForm\""));
        assertFalse(get(a,issued).body().contains("id=\"reserveResult\""));
    }
    @Test void reserveExhaustionAndConcurrentIssuanceAndSubmission() throws Exception {
        var a=browser();
        String csrf=field(get(a,"/assessment?lang=en").body(),"csrf");
        String start="subject=cs&csrf="+csrf,route="/assessment/start?lang=en";
        String first;
        try(var pool=Executors.newVirtualThreadPerTaskExecutor()){
            var x=pool.submit(()->post(a,route,start));var y=pool.submit(()->post(a,route,start));
            first=path(redirect(x.get(15,TimeUnit.SECONDS)));
            assertEquals(first,path(redirect(y.get(15,TimeUnit.SECONDS))));
            var p=pool.submit(()->post(a,first,"answer=213&csrf="+csrf));
            var q=pool.submit(()->post(a,first,"answer=0&csrf="+csrf));
            var statuses=java.util.List.of(p.get(15,TimeUnit.SECONDS).statusCode(),q.get(15,TimeUnit.SECONDS).statusCode());
            assertTrue(statuses.contains(303));assertTrue(statuses.contains(409));
        }
        var issued=new java.util.HashSet<String>();issued.add(first);
        for(int i=1;i<6;i++){
            String next=path(redirect(post(a,route,start)));assertTrue(issued.add(next));redirect(post(a,next,"answer=0&csrf="+csrf));
        }
        assertEquals("/assessment?lang=en",path(redirect(post(a,route,start))));
        assertTrue(get(a,"/history?lang=en").body().contains("id=\"attemptCount\">0"));
        assertTrue(get(a,"/?lang=en").body().contains("id=\"xpValue\">0 XP"));
        String math=path(redirect(post(a,route,"subject=math&csrf="+csrf)));
        assertTrue(get(a,math).body().contains("RES-R1-M01"));
    }
    @Test void labsPageAndModulesAreAvailable() throws Exception {
        var c=browser();for(String lang:new String[]{"ru","kk","en"})assertEquals(200,get(c,"/labs?lang="+lang).statusCode());
        assertEquals(400,get(c,"/labs?lang=xx").statusCode());
        assertTrue(get(c,"/labs?lang=en").body().contains("id=\"labs\""));
        assertEquals(200,get(c,"/labs-model.mjs").statusCode());
        assertEquals(200,get(c,"/labs-ui.mjs").statusCode());
    }
    @Test void concurrentSubmissionsOnlyOneFirstAttempt() throws Exception {
        var c=browser();String route="/learn/fm/1?lang=en";
        String one=form(get(c,route).body(),"7/8"),two=form(get(c,route).body(),"7/8");
        try(var pool=Executors.newVirtualThreadPerTaskExecutor()){
            var a=pool.submit(()->post(c,route,one));var b=pool.submit(()->post(c,route,two));
            assertEquals(303,a.get(15,TimeUnit.SECONDS).statusCode());assertEquals(303,b.get(15,TimeUnit.SECONDS).statusCode());
        }
        String history=get(c,"/history?lang=en").body();
        assertTrue(history.contains("id=\"attemptCount\">2"));assertTrue(history.contains("id=\"firstScore\">1/1"));
    }
}
