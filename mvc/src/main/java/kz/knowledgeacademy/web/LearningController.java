package kz.knowledgeacademy.web;

import jakarta.servlet.http.*;
import kz.knowledgeacademy.bank.QuestionBank;
import kz.knowledgeacademy.learning.LearningHistory;
import kz.knowledgeacademy.learning.TransferService;
import kz.knowledgeacademy.learning.TutorService;
import kz.knowledgeacademy.learning.MasteryService;
import kz.knowledgeacademy.learning.LearningProgress;
import kz.knowledgeacademy.learning.RecallDraftStore;
import java.util.*;
import org.springframework.http.*;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.web.servlet.view.RedirectView;

@Controller
public class LearningController {
    private final QuestionBank banks;
    private final LearningHistory history;
    private final BrowserLearner browser;
    private final TransferService transfers;
    private final TutorService tutor;
    private final MasteryService mastery;
    private final LearningProgress progress;
    private final RecallDraftStore recall;
    public LearningController(QuestionBank banks,LearningHistory history,BrowserLearner browser,TransferService transfers,TutorService tutor,MasteryService mastery,LearningProgress progress,RecallDraftStore recall){this.banks=banks;this.history=history;this.browser=browser;this.transfers=transfers;this.tutor=tutor;this.mastery=mastery;this.progress=progress;this.recall=recall;}
    private static String language(String lang){
        if(!Set.of("ru","kk","en").contains(lang))throw new ResponseStatusException(HttpStatus.BAD_REQUEST,"Unknown language");
        return lang;
    }
    private void privatePage(HttpServletResponse res){res.setHeader(HttpHeaders.CACHE_CONTROL,"no-store");}
    @GetMapping("/")
    public String home(@RequestParam(defaultValue="ru") String lang,Model model,HttpServletRequest req,HttpServletResponse res){
        model.addAttribute("lang",language(lang));privatePage(res);
        UUID learner=browser.getOrCreate(req,res);
        model.addAttribute("banks",banks.banks());model.addAttribute("total",banks.total());
        var due=progress.queue(learner);
        model.addAttribute("dueCount",due.size());
        String mode=tutor.mode(learner);
        model.addAttribute("tutorMode",mode);
        model.addAttribute("mathStart","senior".equals(mode)?"dm":"fm");
        model.addAttribute("nextActivity",nextActivity(learner,lang,due,mode));
        model.addAttribute("summary",history.summary(learner));model.addAttribute("rewards",progress.rewards(learner));model.addAttribute("missionGoals",List.of(5,10,15));model.addAttribute("csrf",browser.csrf(req));return "home";
    }
    public record NextActivity(String bank,int number,UUID attempt,String kind) {}
    private NextActivity nextActivity(UUID learner,String lang,List<LearningProgress.Review> due,String mode){
        if(!due.isEmpty()){
            var r=due.getFirst();
            return new NextActivity(r.bank(),r.number(),null,"review");
        }
        for(var a:history.recent(learner)){
            var b=banks.bank(a.getBankId()).orElse(null);
            if(b==null||a.getQuestionNumber()<1||a.getQuestionNumber()>b.count())continue;
            var q=banks.question(b.id(),a.getQuestionNumber(),lang);
            if(!q.id().equals(a.getQuestionId()))continue;
            var extra=banks.extra(b.id(),a.getQuestionNumber(),lang);
            if(extra.filter(e->!e.transferPrompt().isBlank()).isPresent()
                && transfers.result(learner,a.getId(),b.id(),a.getQuestionNumber(),lang).isEmpty())
                return new NextActivity(b.id(),a.getQuestionNumber(),a.getId(),"finish");
            var next=tutor.recommend(learner,b.id(),a.getQuestionNumber());
            if(next.isPresent())return new NextActivity(b.id(),next.get().number(),null,"continue");
            return new NextActivity(b.id(),a.getQuestionNumber(),a.getId(),"recap");
        }
        return new NextActivity("senior".equals(mode)?"dm":"fm",1,null,"start");
    }
    @PostMapping("/learning-style")
    public RedirectView learningStyle(@RequestParam(defaultValue="ru") String lang,@RequestParam String mode,@RequestParam String csrf,HttpServletRequest req,HttpServletResponse res){
        language(lang);privatePage(res);
        try{tutor.changeMode(browser.require(req,csrf),mode);}catch(IllegalArgumentException e){throw new ResponseStatusException(HttpStatus.BAD_REQUEST,"Invalid mode");}
        var redirect=new RedirectView("/?lang="+lang,true);redirect.setExposeModelAttributes(false);redirect.setStatusCode(HttpStatus.SEE_OTHER);return redirect;
    }
    @GetMapping("/review")
    public String review(@RequestParam(defaultValue="ru") String lang,Model model,HttpServletRequest req,HttpServletResponse res){
        model.addAttribute("lang",language(lang));privatePage(res);
        UUID learner=browser.getOrCreate(req,res);model.addAttribute("reviews",progress.queue(learner));return "review";
    }
    @PostMapping("/mission")
    public RedirectView mission(@RequestParam(defaultValue="ru") String lang,@RequestParam int goal,@RequestParam String csrf,HttpServletRequest req,HttpServletResponse res){
        language(lang);privatePage(res);
        try{progress.goal(browser.require(req,csrf),goal);}catch(IllegalArgumentException e){throw new ResponseStatusException(HttpStatus.BAD_REQUEST,"Invalid goal");}
        var redirect=new RedirectView("/?lang="+lang,true);redirect.setExposeModelAttributes(false);redirect.setStatusCode(HttpStatus.SEE_OTHER);return redirect;
    }
    @GetMapping("/knowledge")
    public String knowledge(@RequestParam(defaultValue="ru") String lang,
            @RequestParam(defaultValue="all") String subject,@RequestParam(defaultValue="all") String view,
            Model model,HttpServletRequest req,HttpServletResponse res){
        model.addAttribute("lang",language(lang));privatePage(res);
        if(!Set.of("all","math","english","cs","mixed").contains(subject)
            ||!Set.of("all","started","practice","new","progress").contains(view))
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST,"Invalid knowledge filter");
        UUID learner=browser.getOrCreate(req,res);
        var rows=mastery.map(learner).stream().filter(s->subject.equals("all")||subject.equals(skillSubject(s.bank()))).toList();
        model.addAttribute("subject",subject);model.addAttribute("view",view);
        model.addAttribute("topicTotal",rows.size());
        model.addAttribute("topicStarted",rows.stream().filter(s->s.evidence().attempted()>0).count());
        model.addAttribute("topicPractice",rows.stream().filter(s->s.evidence().status().equals("practice")).count());
        model.addAttribute("topicProgress",rows.stream().filter(s->s.evidence().status().equals("progress")).count());
        var visible=rows.stream().filter(s->switch(view){
            case "started" -> s.evidence().attempted()>0;
            case "practice" -> s.evidence().status().equals("practice");
            case "new" -> s.evidence().attempted()==0;
            case "progress" -> s.evidence().status().equals("progress");
            default -> true;
        }).sorted(Comparator.comparingInt(s->skillPriority(s.evidence()))).toList();
        model.addAttribute("skills",visible);return "knowledge";
    }
    private static String skillSubject(String bank){
        return switch(bank){case "ef","rw","de" -> "english";case "cs" -> "cs";case "pi" -> "mixed";default -> "math";};
    }
    private static int skillPriority(MasteryService.Evidence e){
        if(e.status().equals("practice"))return 0;
        if(e.attempted()>0&&e.status().equals("insufficient"))return 1;
        if(e.status().equals("progress"))return 2;
        return 3;
    }
    @GetMapping("/history")
    public String history(@RequestParam(defaultValue="ru") String lang,Model model,HttpServletRequest req,HttpServletResponse res){
        model.addAttribute("lang",language(lang));privatePage(res);
        UUID learner=browser.getOrCreate(req,res);
        model.addAttribute("summary",history.summary(learner));model.addAttribute("attempts",history.recent(learner));return "history";
    }
    @GetMapping("/learn/{bank}/{number}")
    public String learn(@PathVariable String bank,@PathVariable int number,@RequestParam(defaultValue="ru") String lang,@RequestParam(required=false) UUID attempt,Model model,HttpServletRequest req,HttpServletResponse res){
        language(lang);privatePage(res);
        var q=question(bank,number,lang);
        UUID learner;
        if(attempt!=null){
            learner=browser.existing(req).orElseThrow(()->new ResponseStatusException(HttpStatus.NOT_FOUND));
            var a=history.result(learner,attempt).filter(x->x.getBankId().equals(bank)&&x.getQuestionId().equals(q.id())&&x.getQuestionNumber()==number)
                .orElseThrow(()->new ResponseStatusException(HttpStatus.NOT_FOUND));
            var checked=banks.check(bank,number,lang,a.getAnswer());
            model.addAttribute("result",new QuestionBank.Result(a.isCorrect(),checked.expected(),checked.explanation()));
            model.addAttribute("errorKind",a.isCorrect()?"correct":banks.choiceRationale(bank,number,lang,a.getAnswer()).isPresent()?"choice":"unknown");
            model.addAttribute("submittedAnswer",q.options().stream().filter(o->o.value().equals(a.getAnswer())).map(QuestionBank.Option::label).findFirst().orElse(a.getAnswer()));
            String skill=banks.skillItems(bank).get(number-1).skill();
            String lab=switch(skill){
                case "fractions" -> "fractionLab";
                case "equations","linear_equations" -> "equationLab";
                case "quadratics" -> "quadraticLab";
                case "right_triangles_trigonometry" -> "triangleLab";
                case "binary_search_steps" -> "binarySearchLab";
                case "bubble_sort_pass" -> "bubbleSortLab";
                default -> null;
            };
            model.addAttribute("contextLab",lab);
            model.addAttribute("extra",banks.extra(bank,number,lang,learner.toString()).orElse(null));
            model.addAttribute("parentAttempt",a.getId());
            if(banks.extra(bank,number,lang).filter(e->!e.recallPrompt().isBlank()).isPresent())model.addAttribute("recallDraft",recall.find(learner,q.id(),lang).orElse(null));
            model.addAttribute("transferResult",transfers.result(learner,a.getId(),bank,number,lang).orElse(null));
            model.addAttribute("tutorError",tutor.error(bank,number,lang,a.getAnswer(),a.isCorrect()));
            model.addAttribute("recommendation",tutor.recommend(learner,bank,number).orElse(null));
            model.addAttribute("assistance",a.getAssistance());
        }else{learner=browser.getOrCreate(req,res);}
        model.addAttribute("guidedAvailable",banks.extra(bank,number,lang).isPresent());
        model.addAttribute("question",banks.question(bank,number,lang,learner.toString()));model.addAttribute("bank",banks.bank(bank).orElseThrow());model.addAttribute("lang",lang);
        model.addAttribute("draftScope",learner.toString());model.addAttribute("tutorMode",tutor.mode(learner));model.addAttribute("hintDepth",tutor.depth(learner,q.id()));
        model.addAttribute("summary",history.summary(learner));model.addAttribute("csrf",browser.csrf(req));model.addAttribute("submission",UUID.randomUUID());
        return "learn";
    }
    @PostMapping("/learn/{bank}/{number}")
    public RedirectView submit(@PathVariable String bank,@PathVariable int number,@RequestParam(defaultValue="ru") String lang,@RequestParam String answer,@RequestParam UUID submission,@RequestParam String csrf,HttpServletRequest req,HttpServletResponse res){
        language(lang);privatePage(res);question(bank,number,lang);
        UUID learner=browser.require(req,csrf);
        try{
            var a=history.submit(learner,submission,bank,number,lang,answer);
            var redirect=new RedirectView("/learn/"+bank+"/"+number+"?lang="+lang+"&attempt="+a.getId(),true);
            redirect.setExposeModelAttributes(false);redirect.setStatusCode(HttpStatus.SEE_OTHER);return redirect;
        }catch(IllegalArgumentException e){throw new ResponseStatusException(HttpStatus.BAD_REQUEST,"Invalid answer");}
        catch(LearningHistory.SubmissionConflict e){throw new ResponseStatusException(HttpStatus.CONFLICT,"Submission already used");}
    }
    @PostMapping("/learn/{bank}/{number}/hint")
    @ResponseBody
    public TutorService.Hint hint(@PathVariable String bank,@PathVariable int number,@RequestParam(defaultValue="ru") String lang,@RequestParam int depth,@RequestParam String csrf,HttpServletRequest req,HttpServletResponse res){
        language(lang);privatePage(res);question(bank,number,lang);UUID learner=browser.require(req,csrf);
        try{return tutor.hint(learner,bank,number,lang,depth);}catch(IllegalArgumentException e){throw new ResponseStatusException(HttpStatus.BAD_REQUEST,"Invalid hint stage");}
    }
    @PostMapping("/learn/{bank}/{number}/solution")
    @ResponseBody
    public TutorService.Guided solution(@PathVariable String bank,@PathVariable int number,@RequestParam(defaultValue="ru") String lang,@RequestParam String csrf,HttpServletRequest req,HttpServletResponse res){
        language(lang);privatePage(res);question(bank,number,lang);
        UUID learner=browser.require(req,csrf);
        try{return tutor.solution(learner,bank,number,lang);}catch(NoSuchElementException e){throw new ResponseStatusException(HttpStatus.NOT_FOUND,"Detailed solution unavailable");}
    }
    @PostMapping("/learn/{bank}/{number}/tutor-mode")
    public RedirectView tutorMode(@PathVariable String bank,@PathVariable int number,@RequestParam(defaultValue="ru") String lang,@RequestParam String mode,@RequestParam String csrf,HttpServletRequest req,HttpServletResponse res){
        language(lang);privatePage(res);question(bank,number,lang);
        try{tutor.changeMode(browser.require(req,csrf),mode);}catch(IllegalArgumentException e){throw new ResponseStatusException(HttpStatus.BAD_REQUEST,"Invalid mode");}
        var redirect=new RedirectView("/learn/"+bank+"/"+number+"?lang="+lang,true);redirect.setExposeModelAttributes(false);redirect.setStatusCode(HttpStatus.SEE_OTHER);return redirect;
    }
    @PostMapping("/learn/{bank}/{number}/transfer")
    public RedirectView transfer(@PathVariable String bank,@PathVariable int number,@RequestParam(defaultValue="ru") String lang,@RequestParam UUID parent,@RequestParam String answer,@RequestParam String csrf,HttpServletRequest req,HttpServletResponse res){
        language(lang);privatePage(res);question(bank,number,lang);
        UUID learner=browser.require(req,csrf);
        try{
            transfers.submit(learner,parent,bank,number,lang,answer);
            var redirect=new RedirectView("/learn/"+bank+"/"+number+"?lang="+lang+"&attempt="+parent+"#transferPrompt",true);
            redirect.setExposeModelAttributes(false);redirect.setStatusCode(HttpStatus.SEE_OTHER);return redirect;
        }catch(NoSuchElementException e){throw new ResponseStatusException(HttpStatus.NOT_FOUND);}
        catch(IllegalArgumentException e){throw new ResponseStatusException(HttpStatus.BAD_REQUEST,"Invalid answer");}
        catch(LearningHistory.SubmissionConflict e){throw new ResponseStatusException(HttpStatus.CONFLICT,"Transfer already answered");}
    }
    @GetMapping("/memory")
    public String memory(@RequestParam(defaultValue="ru") String lang,Model model,HttpServletRequest req,HttpServletResponse res){
        model.addAttribute("lang",language(lang));privatePage(res);
        UUID learner=browser.getOrCreate(req,res);
        model.addAttribute("drafts",recall.list(learner));
        model.addAttribute("dueCount",progress.queue(learner).size());
        return "memory";
    }
    @PostMapping("/learn/{bank}/{number}/recall")
    public RedirectView recallDraft(@PathVariable String bank,@PathVariable int number,
            @RequestParam(defaultValue="ru") String lang,@RequestParam UUID parent,
            @RequestParam String action,@RequestParam(defaultValue="") String draft,
            @RequestParam String csrf,HttpServletRequest req,HttpServletResponse res){
        language(lang);privatePage(res);
        UUID learner=browser.require(req,csrf);
        var q=question(bank,number,lang);
        history.result(learner,parent).filter(a->a.getBankId().equals(bank)&&a.getQuestionId().equals(q.id())&&a.getQuestionNumber()==number)
            .orElseThrow(()->new ResponseStatusException(HttpStatus.NOT_FOUND));
        if(banks.extra(bank,number,lang).filter(e->!e.recallPrompt().isBlank()).isEmpty())
            throw new ResponseStatusException(HttpStatus.NOT_FOUND);
        if(!Set.of("save","delete").contains(action)||draft.length()>2000||draft.indexOf(0)>=0)
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST,"Invalid recall draft");
        if(action.equals("delete")||draft.isBlank())recall.delete(learner,q.id(),lang);
        else recall.save(learner,q.id(),lang,parent,draft);
        var redirect=new RedirectView("/learn/"+bank+"/"+number+"?lang="+lang+"&attempt="+parent,true);
        redirect.setExposeModelAttributes(false);redirect.setStatusCode(HttpStatus.SEE_OTHER);return redirect;
    }
    private QuestionBank.Question question(String bank,int number,String lang){
        try{return banks.question(bank,number,lang);}
        catch(NoSuchElementException e){throw new ResponseStatusException(HttpStatus.NOT_FOUND,"Question not found");}
    }
}
