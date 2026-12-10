package kz.knowledgeacademy;

import java.net.URI;
import java.net.http.*;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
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
    private final HttpClient client=HttpClient.newHttpClient();
    private HttpResponse<String> get(String path) throws Exception {
        return client.send(HttpRequest.newBuilder(URI.create("http://127.0.0.1:"+port+path)).GET().build(),HttpResponse.BodyHandlers.ofString());
    }
    private HttpResponse<String> post(String path,String answer) throws Exception {
        return client.send(HttpRequest.newBuilder(URI.create("http://127.0.0.1:"+port+path)).header("Content-Type","application/x-www-form-urlencoded").POST(HttpRequest.BodyPublishers.ofString("answer="+URLEncoder.encode(answer,StandardCharsets.UTF_8))).build(),HttpResponse.BodyHandlers.ofString());
    }
    @Test void allBanksLoadAndRender() throws Exception {
        assertEquals(14,bank.banks().size());assertEquals(1149,bank.total());
        assertEquals(200,get("/").statusCode());
        for(var b:bank.banks()) assertEquals(200,get("/learn/"+b.id()+"/1?lang=ru").statusCode(),b.id());
    }
    @Test void serverChecksFractionAndDoesNotRenderResultBeforeSubmission() throws Exception {
        var before=get("/learn/fm/1?lang=en");
        assertEquals(200,before.statusCode());assertFalse(before.body().contains("id=\"result\""));
        assertFalse(before.body().contains("7/8"));
        var response=post("/learn/fm/1?lang=en","0.875");
        assertEquals(200,response.statusCode());assertTrue(response.body().contains("Correct"));assertTrue(response.body().contains("7/8"));
        assertFalse(bank.check("fm",1,"en","0").correct());
    }
    @Test void choicesAndInvalidRequests() throws Exception {
        assertTrue(bank.check("ef",1,"ru","an").correct());
        assertEquals(400,post("/learn/ef/1","arbitrary").statusCode());
        assertEquals(404,get("/learn/unknown/1").statusCode());
        assertEquals(404,get("/learn/fm/999").statusCode());
        assertEquals(400,get("/learn/fm/1?lang=unknown").statusCode());
        assertEquals(404,get("/question-bank/r13_1_math_foundation.json").statusCode());
    }
}
