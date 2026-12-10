package kz.knowledgeacademy.web;

import jakarta.servlet.http.*;
import java.util.Set;
import kz.knowledgeacademy.learning.KnowledgeGalaxy;
import kz.knowledgeacademy.learning.LearningProgress;
import org.springframework.http.*;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

@Controller
public class GalaxyController {
    private final KnowledgeGalaxy galaxy;
    private final BrowserLearner browser;
    private final LearningProgress progress;
    public GalaxyController(KnowledgeGalaxy galaxy,BrowserLearner browser,LearningProgress progress){
        this.galaxy=galaxy;this.browser=browser;this.progress=progress;
    }
    @GetMapping("/galaxy")
    public String galaxy(@RequestParam(defaultValue="ru") String lang, @RequestParam(defaultValue="all") String subject,
                         Model model,HttpServletRequest req,HttpServletResponse res){
        if(!Set.of("ru","kk","en").contains(lang)||!Set.of("all","math","english","cs").contains(subject))
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST,"Invalid Galaxy filter");
        res.setHeader(HttpHeaders.CACHE_CONTROL,"no-store");
        var learner=browser.getOrCreate(req,res);
        model.addAttribute("lang",lang);model.addAttribute("subject",subject);
        model.addAttribute("routes",galaxy.routes(learner,lang).stream().filter(r->subject.equals("all")||(r.id().equals(subject)||r.id().startsWith(subject+"-"))).toList());
        model.addAttribute("dueCount",progress.queue(learner).size());
        return "galaxy";
    }
}
