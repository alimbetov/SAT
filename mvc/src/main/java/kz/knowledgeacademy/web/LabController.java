package kz.knowledgeacademy.web;
import java.util.Set;
import java.util.UUID;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import kz.knowledgeacademy.learning.LearningHistory;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;
import org.springframework.http.HttpStatus;
import org.springframework.web.server.ResponseStatusException;
@Controller
public class LabController {
 private final BrowserLearner browser;
 private final LearningHistory history;
 public LabController(BrowserLearner browser,LearningHistory history){this.browser=browser;this.history=history;}
 @GetMapping("/labs")
 public String labs(@RequestParam(defaultValue="ru") String lang,@RequestParam(required=false) UUID attempt,
                    @RequestParam(required=false) String focus,Model model,HttpServletRequest req,HttpServletResponse res){
  if(!Set.of("ru","kk","en").contains(lang))throw new ResponseStatusException(HttpStatus.BAD_REQUEST);
  if(focus!=null&&!Set.of("fractionLab","equationLab","quadraticLab","triangleLab","bubbleSortLab","binarySearchLab").contains(focus))
      throw new ResponseStatusException(HttpStatus.BAD_REQUEST);
  if(attempt!=null){
   res.setHeader("Cache-Control","no-store");
   var learner=browser.existing(req).orElseThrow(()->new ResponseStatusException(HttpStatus.NOT_FOUND));
   var a=history.result(learner,attempt).orElseThrow(()->new ResponseStatusException(HttpStatus.NOT_FOUND));
   model.addAttribute("returnBank",a.getBankId());model.addAttribute("returnNumber",a.getQuestionNumber());model.addAttribute("returnAttempt",a.getId());
  }
  model.addAttribute("lang",lang);model.addAttribute("focus",focus);return "labs";
 }
}
