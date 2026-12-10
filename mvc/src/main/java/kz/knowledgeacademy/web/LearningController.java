package kz.knowledgeacademy.web;

import kz.knowledgeacademy.bank.QuestionBank;
import java.util.NoSuchElementException;
import java.util.Set;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

@Controller
public class LearningController {
    private final QuestionBank banks;
    public LearningController(QuestionBank banks) { this.banks=banks; }
    private static String language(String lang) {
        if (!Set.of("ru","kk","en").contains(lang)) throw new ResponseStatusException(HttpStatus.BAD_REQUEST,"Unknown language");
        return lang;
    }
    @GetMapping("/")
    public String home(@RequestParam(defaultValue="ru") String lang,Model model) {
        model.addAttribute("lang",language(lang));
        model.addAttribute("banks",banks.banks());
        model.addAttribute("total",banks.total());
        return "home";
    }
    @GetMapping("/learn/{bank}/{number}")
    public String learn(@PathVariable String bank,@PathVariable int number,@RequestParam(defaultValue="ru") String lang,Model model) {
        return page(bank,number,lang,model);
    }
    @PostMapping("/learn/{bank}/{number}")
    public String submit(@PathVariable String bank,@PathVariable int number,@RequestParam(defaultValue="ru") String lang,@RequestParam String answer,Model model) {
        page(bank,number,lang,model);
        try { model.addAttribute("result",banks.check(bank,number,lang,answer)); }
        catch (IllegalArgumentException e) { throw new ResponseStatusException(HttpStatus.BAD_REQUEST,e.getMessage()); }
        return "learn";
    }
    private String page(String bank,int number,String lang,Model model) {
        language(lang);
        try {
            model.addAttribute("question",banks.question(bank,number,lang));
            model.addAttribute("bank",banks.bank(bank).orElseThrow());
            model.addAttribute("lang",lang);
            return "learn";
        } catch (NoSuchElementException e) { throw new ResponseStatusException(HttpStatus.NOT_FOUND,"Question not found"); }
    }
}
