package kz.knowledgeacademy.web;
import jakarta.servlet.http.*;
import java.util.*;
import kz.knowledgeacademy.learning.*;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.web.servlet.view.RedirectView;
@Controller
@RequestMapping("/assessment")
public class ReserveController {
 private final ReserveAssessment assessment;private final BrowserLearner browser;
 public ReserveController(ReserveAssessment assessment,BrowserLearner browser){this.assessment=assessment;this.browser=browser;}
 private void prepare(String lang,HttpServletResponse res){if(!Set.of("ru","kk","en").contains(lang))throw new ResponseStatusException(HttpStatus.BAD_REQUEST);res.setHeader(HttpHeaders.CACHE_CONTROL,"no-store");}
 private RedirectView redirect(String path){var r=new RedirectView(path,true);r.setExposeModelAttributes(false);r.setStatusCode(HttpStatus.SEE_OTHER);return r;}
 @GetMapping
 public String home(@RequestParam(defaultValue="ru") String lang,Model model,HttpServletRequest req,HttpServletResponse res){
  prepare(lang,res);var learner=browser.getOrCreate(req,res);model.addAttribute("lang",lang);model.addAttribute("subjects",List.of("math","cs"));model.addAttribute("csrf",browser.csrf(req));model.addAttribute("math",assessment.summary(learner,"math"));model.addAttribute("cs",assessment.summary(learner,"cs"));return "assessment";
 }
 @PostMapping("/start")
 public RedirectView start(@RequestParam(defaultValue="ru") String lang,@RequestParam String subject,@RequestParam String csrf,HttpServletRequest req,HttpServletResponse res){
  prepare(lang,res);var learner=browser.require(req,csrf);
  try{return redirect(assessment.issue(learner,subject).map(id->"/assessment/"+id+"?lang="+lang).orElse("/assessment?lang="+lang));}catch(IllegalArgumentException e){throw new ResponseStatusException(HttpStatus.BAD_REQUEST);}
 }
 @GetMapping("/{id}")
 public String view(@PathVariable UUID id,@RequestParam(defaultValue="ru") String lang,Model model,HttpServletRequest req,HttpServletResponse res){
  prepare(lang,res);var learner=browser.existing(req).orElseThrow(()->new ResponseStatusException(HttpStatus.NOT_FOUND));
  try{model.addAttribute("item",assessment.view(learner,id,lang));}catch(NoSuchElementException e){throw new ResponseStatusException(HttpStatus.NOT_FOUND);}
  model.addAttribute("lang",lang);model.addAttribute("csrf",browser.csrf(req));return "assessment-item";
 }
 @PostMapping("/{id}")
 public RedirectView submit(@PathVariable UUID id,@RequestParam(defaultValue="ru") String lang,@RequestParam String answer,@RequestParam String csrf,HttpServletRequest req,HttpServletResponse res){
  prepare(lang,res);try{assessment.submit(browser.require(req,csrf),id,answer);return redirect("/assessment/"+id+"?lang="+lang);}
  catch(NoSuchElementException e){throw new ResponseStatusException(HttpStatus.NOT_FOUND);}catch(IllegalArgumentException e){throw new ResponseStatusException(HttpStatus.BAD_REQUEST);}catch(LearningHistory.SubmissionConflict e){throw new ResponseStatusException(HttpStatus.CONFLICT);}
 }
}
