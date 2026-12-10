package kz.knowledgeacademy.web;
import java.util.Set;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;
import org.springframework.http.HttpStatus;
import org.springframework.web.server.ResponseStatusException;
@Controller
public class LabController {
 @GetMapping("/labs")
 public String labs(@RequestParam(defaultValue="ru") String lang,Model model){
  if(!Set.of("ru","kk","en").contains(lang))throw new ResponseStatusException(HttpStatus.BAD_REQUEST);
  model.addAttribute("lang",lang);return "labs";
 }
}
