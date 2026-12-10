package kz.knowledgeacademy.bank;

import java.io.InputStream;
import java.util.*;
import org.springframework.core.io.ClassPathResource;
import org.springframework.stereotype.Service;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

@Service
public final class QuestionBank {
    public record Bank(String id, String title, String file, int count) {}
    public record Option(String value, String label) {}
    // Separate presentation DTO: answer keys and solutions are not present before submission.
    public record Question(String id, String stem, String passage, String given, List<Option> options,
                           String hint, int number, int total) {}
    public record Result(boolean correct, String expected, String explanation) {}
    private static final List<Bank> BANKS = List.of(
        new Bank("fm","Math Foundation","r13_1_math_foundation.json",40),
        new Bank("sm","SAT Math","r13_2_sat_math.json",60),
        new Bank("cs","Computer Science","computer_science_foundation.json",100),
        new Bank("dm","Math Diagnostic","canonical_legacy_math_d1.json",120),
        new Bank("da","Algebra Drills","canonical_legacy_drills_algebra.json",100),
        new Bank("dv","Advanced Math Drills","canonical_legacy_drills_advanced.json",180),
        new Bank("dp","Data Analysis Drills","canonical_legacy_drills_psd.json",140),
        new Bank("dg","Geometry & Trigonometry","canonical_legacy_drills_geo.json",80),
        new Bank("mm","Mixed Math Practice","canonical_legacy_math_mixed.json",80),
        new Bank("tm","Timed Math Practice (learning)","canonical_legacy_timed_math.json",44),
        new Bank("ef","English Foundation","r13_3_english_foundation.json",132),
        new Bank("rw","SAT Reading & Writing","r13_4_sat_reading_writing.json",120),
        new Bank("de","English Diagnostic","canonical_legacy_english_d1.json",80),
        new Bank("pi","Diagnostic Pilot","canonical_legacy_diagnostic_pilot.json",25)
    );
    private final Map<String,List<JsonNode>> content;
    public QuestionBank(ObjectMapper mapper) {
        Map<String,List<JsonNode>> data = new LinkedHashMap<>();
        Set<String> ids = new HashSet<>();
        for (Bank bank : BANKS) {
            try (InputStream in = new ClassPathResource("question-bank/" + bank.file()).getInputStream()) {
                JsonNode questions = mapper.readTree(in).path("questions");
                if (!questions.isArray() || questions.size() != bank.count()) throw new IllegalStateException("Bank count: " + bank.id());
                List<JsonNode> rows = new ArrayList<>();
                for (JsonNode q : questions) {
                    String id = text(q,"id");
                    if (id.isBlank() || !ids.add(id)) throw new IllegalStateException("Duplicate or empty question id: " + id);
                    rows.add(q);
                }
                data.put(bank.id(), List.copyOf(rows));
            } catch (Exception e) { throw new IllegalStateException("Cannot load " + bank.id(), e); }
        }
        content = Map.copyOf(data);
    }
    public List<Bank> banks() { return BANKS; }
    public int total() { return BANKS.stream().mapToInt(Bank::count).sum(); }
    public Optional<Bank> bank(String id) { return BANKS.stream().filter(b -> b.id().equals(id)).findFirst(); }
    private JsonNode raw(String bank, int number) {
        var rows = content.get(bank);
        if (rows == null || number < 1 || number > rows.size()) throw new NoSuchElementException("Question not found");
        return rows.get(number - 1);
    }
    private static String text(JsonNode q,String field) { return q.path(field).asText(""); }
    private static String localized(JsonNode q,String lang) {
        String value = q.path(lang).asText("");
        return value.isBlank() ? q.path("en").asText("") : value;
    }
    private static List<Integer> choiceOrder(JsonNode q,String profileSeed) {
        List<Integer> order=new ArrayList<>();
        for(int i=0;i<q.path("options_en").size();i++)order.add(i);
        if(profileSeed!=null && "profile_permute_v1".equals(text(q,"choice_order_policy"))) {
            Collections.shuffle(order,new Random((profileSeed+"|"+text(q,"id")).hashCode()));
        }
        return order;
    }
    public Question question(String bank,int number,String lang) {
        return question(bank,number,lang,null);
    }
    public Question question(String bank,int number,String lang,String profileSeed) {
        var q = raw(bank,number);
        List<Option> options = new ArrayList<>();
        var original = q.path("options_en");
        for (int i:choiceOrder(q,profileSeed)) {
            String value = original.get(i).asText();
            String label = localized(q.path("options_localized").path(i),lang);
            options.add(new Option(value,label.isBlank()?value:label));
        }
        String stem = localized(q.path("stem"),lang);
        if (stem.isBlank()) stem = text(q,"stem_en");
        if (stem.isBlank()) stem = text(q,"prompt_en");
        return new Question(text(q,"id"),stem,text(q,"passage_en"),text(q,"given"),List.copyOf(options),
            localized(q.path("pedagogy").path("hint"),lang),number,content.get(bank).size());
    }
    public Optional<String> progressiveHint(String bank,int number,String lang,int depth){
        if(depth<1||depth>3)throw new IllegalArgumentException("Invalid hint depth");
        var hints=raw(bank,number).path("pedagogy").path("progressive_hints");
        if(!hints.isArray()||hints.size()!=3)return Optional.empty();
        String value=hints.path(depth-1).path(lang).asText("");
        return value.isBlank()?Optional.empty():Optional.of(value);
    }
    public record SkillItem(int number,String id,String skill,String difficulty){}
    public List<SkillItem> skillItems(String bank){
        var rows=content.get(bank);if(rows==null)throw new NoSuchElementException();
        List<SkillItem> result=new ArrayList<>();
        for(int i=0;i<rows.size();i++){var q=rows.get(i);String difficulty=text(q,"difficulty");if(difficulty.isBlank())difficulty=text(q,"level");String skill=text(q,"skill");result.add(new SkillItem(i+1,text(q,"id"),skill.isBlank()?"other":skill,difficulty));}
        return List.copyOf(result);
    }
    public Optional<String> choiceRationale(String bank,int number,String lang,String answer){
        var q=raw(bank,number);
        if(!q.path("options_en").isArray())return Optional.empty();
        String value=localized(q.path("pedagogy").path("option_rationales").path(answer),lang);
        return value.isBlank()?Optional.empty():Optional.of(value);
    }
    public Optional<ExtraLesson> extra(String bank,int number,String lang){
        return extra(bank,number,lang,null);
    }
    public Optional<ExtraLesson> extra(String bank,int number,String lang,String profileSeed){
        var q=raw(bank,number);var p=q.path("pedagogy");
        if(!p.isObject())return Optional.empty();
        List<String> steps=new ArrayList<>();
        for(var step:p.path("steps"))steps.add(localized(step,lang));
        List<ExtraLesson.ChoiceRationale> choices=new ArrayList<>();
        var original=q.path("options_en");
        var order=choiceOrder(q,profileSeed);
        for(int pos=0;pos<order.size();pos++){
            int i=order.get(pos);
            String value=original.get(i).asText();
            String rationale=localized(p.path("option_rationales").path(value),lang);
            String label=localized(q.path("options_localized").path(i),lang);
            if(!rationale.isBlank())choices.add(new ExtraLesson.ChoiceRationale((char)('A'+pos)+". "+(label.isBlank()?value:label),rationale));
        }
        return Optional.of(new ExtraLesson(localized(p.path("concept"),lang),List.copyOf(steps),
            localized(p.path("check"),lang),localized(p.path("trap"),lang),localized(p.path("alternative"),lang),
            List.copyOf(choices),localized(p.path("transfer").path("prompt"),lang),
            ExtraLesson.visual(p.path("graph")),ExtraLesson.visual(p.path("triangle")),ExtraLesson.visual(p.path("trace")),
            localized(p.path("mnemonic"),lang),localized(p.path("recall_prompt"),lang)));
    }
    public Optional<ExtraLesson.TransferResult> checkTransfer(String bank,int number,String lang,String answer){
        if(answer==null||answer.isBlank()||answer.length()>2000)throw new IllegalArgumentException("Invalid answer");
        var t=raw(bank,number).path("pedagogy").path("transfer");
        if(!t.isObject())return Optional.empty();
        String expected=t.path("answer").asText("");
        // Conservative comparison: do not claim symbolic or program equivalence.
        boolean correct="cs".equals(bank)?expected.strip().equals(answer.strip()):AnswerComparator.equivalent(answer,expected);
        return Optional.of(new ExtraLesson.TransferResult(correct,expected,localized(t.path("solution"),lang)));
    }
    public Result check(String bank,int number,String lang,String answer) {
        var q = raw(bank,number);
        if (answer == null || answer.isBlank() || answer.length() > 2000) throw new IllegalArgumentException("Invalid answer");
        boolean mcq = q.path("options_en").isArray();
        String expected = text(q,mcq?"answer_en":"answer");
        boolean correct;
        if (mcq) {
            boolean valid = false;
            for (JsonNode option : q.path("options_en")) if (option.asText().equals(answer)) valid = true;
            if (!valid) throw new IllegalArgumentException("Unknown choice");
            correct = expected.equals(answer);
            int index = "ABCD".indexOf(text(q,"key"));
            if (index >= 0) {
                String local = localized(q.path("options_localized").path(index),lang);
                if (!local.isBlank()) expected = local;
            }
        } else {
            correct = "CS-040".equals(text(q,"id")) ? expected.equals(answer.strip()) : AnswerComparator.equivalent(answer,expected);
        }
        return new Result(correct,expected,localized(q.path("explanation"),lang));
    }
}
