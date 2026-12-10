package kz.knowledgeacademy.web;

import jakarta.servlet.http.*;
import kz.knowledgeacademy.learning.LearningHistory;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.time.Duration;
import java.util.*;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.*;
import org.springframework.stereotype.Component;
import org.springframework.web.server.ResponseStatusException;

@Component
public class BrowserLearner {
    private static final String COOKIE="academy_learner";
    private static final String CSRF="academy_csrf";
    private final SecureRandom random=new SecureRandom();
    private final LearningHistory history;
    private final boolean secure;
    public BrowserLearner(LearningHistory history,@Value("${academy.cookie.secure:false}") boolean secure){this.history=history;this.secure=secure;}
    private String token(){byte[] bytes=new byte[32];random.nextBytes(bytes);return Base64.getUrlEncoder().withoutPadding().encodeToString(bytes);}
    private String hash(String value){
        try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(value.getBytes(StandardCharsets.UTF_8)));}
        catch(NoSuchAlgorithmException e){throw new IllegalStateException(e);}
    }
    public Optional<UUID> existing(HttpServletRequest req){
        if(req.getCookies()!=null)for(Cookie cookie:req.getCookies()){
            if(COOKIE.equals(cookie.getName())&&cookie.getValue().matches("[A-Za-z0-9_-]{43}"))return history.resolve(hash(cookie.getValue()));
        }
        return Optional.empty();
    }
    public UUID getOrCreate(HttpServletRequest req,HttpServletResponse response){
        var current=existing(req);if(current.isPresent())return current.get();
        String value=token();UUID id=history.createProfile(hash(value));
        response.addHeader(HttpHeaders.SET_COOKIE,ResponseCookie.from(COOKIE,value).httpOnly(true).secure(secure).sameSite("Lax").path("/").maxAge(Duration.ofDays(365)).build().toString());
        return id;
    }
    public String csrf(HttpServletRequest req){
        var session=req.getSession();
        synchronized(session){Object value=session.getAttribute(CSRF);if(value instanceof String s)return s;String s=token();session.setAttribute(CSRF,s);return s;}
    }
    public UUID require(HttpServletRequest req,String supplied){
        var session=req.getSession(false);Object expected=session==null?null:session.getAttribute(CSRF);
        if(!(expected instanceof String s)||supplied==null||!MessageDigest.isEqual(s.getBytes(StandardCharsets.UTF_8),supplied.getBytes(StandardCharsets.UTF_8)))throw new ResponseStatusException(HttpStatus.FORBIDDEN,"Invalid form token");
        return existing(req).orElseThrow(()->new ResponseStatusException(HttpStatus.FORBIDDEN,"Missing learner"));
    }
}
