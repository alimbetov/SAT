package kz.knowledgeacademy.bank;

import java.util.List;
import tools.jackson.databind.JsonNode;

/** Post-attempt presentation model. Never include this in the unanswered question view. */
public record ExtraLesson(String concept,List<String> steps,String check,String trap,String alternative,
                          List<ChoiceRationale> options,String transferPrompt,
                          String graphJson,String triangleJson,String traceJson) {
    public record ChoiceRationale(String choice,String explanation) {}
    public record TransferResult(boolean correct,String expected,String solution) {}
    static String local(JsonNode node,String lang){
        String s=node.path(lang).asText("");
        return s.isBlank()?node.path("en").asText(""):s;
    }
    static String visual(JsonNode node){return node.isObject()?node.toString():"";}
}
