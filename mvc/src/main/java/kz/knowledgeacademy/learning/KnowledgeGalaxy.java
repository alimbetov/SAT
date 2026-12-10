package kz.knowledgeacademy.learning;

import java.util.*;
import kz.knowledgeacademy.bank.QuestionBank;
import org.springframework.stereotype.Service;

/**
 * Curated learning order candidates. Links are advisory, not mastery prerequisites.
 * All evidence is projected from MasteryService; no writes or parallel score model.
 */
@Service
public class KnowledgeGalaxy {
    public record Text(String ru,String kk,String en){
        public String in(String lang){return switch(lang){case "ru"->ru;case "kk"->kk;default->en;};}
    }
    public record Key(String bank,String skill){}
    public record NodeSpec(Key key,Text title,Text reason){}
    public record RouteSpec(String id,Text title,List<NodeSpec> nodes){}
    public record Node(String bank,String skill,String title,String reason,int total,int number,MasteryService.Evidence evidence){
        public String state(){return evidence.attempted()==0?"new":evidence.status();}
    }
    public record Route(String id,String title,List<Node> nodes,Node next){}
    private final MasteryService mastery;
    public KnowledgeGalaxy(MasteryService mastery,QuestionBank bank){
        this.mastery=mastery;
        Set<Key> available=new HashSet<>();
        for(var b:bank.banks())for(var q:bank.skillItems(b.id()))available.add(new Key(b.id(),q.skill()));
        for(var r:specs()) {
            Set<Key> seen=new HashSet<>();
            for(var n:r.nodes())if(!available.contains(n.key())||!seen.add(n.key()))
                throw new IllegalStateException("Invalid Galaxy node "+n.key());
        }
    }
    private static NodeSpec n(String bank,String skill,String ru,String kk,String en,String rr,String rk,String re){
        return new NodeSpec(new Key(bank,skill),new Text(ru,kk,en),new Text(rr,rk,re));
    }
    public static List<RouteSpec> specs(){return List.of(
        new RouteSpec("math",new Text("Алгебра: от дробей к системам","Алгебра: бөлшектен жүйеге","Algebra: fractions to systems"),List.of(
            n("fm","fractions","Дроби","Бөлшектер","Fractions","Начальная практика с числами.","Сандармен бастапқы жаттығу.","Start with number operations."),
            n("fm","equations","Уравнения","Теңдеулер","Equations","Действия с дробями полезны при решении уравнений.","Бөлшек амалдары теңдеу шешуде пайдалы.","Fraction operations help with equations."),
            n("da","linear_equations_two_variables","Два неизвестных","Екі белгісіз","Two-variable equations","После простых уравнений исследуй пары переменных.","Қарапайым теңдеуден кейін айнымалы жұптарын зертте.","After simple equations, explore pairs of variables."),
            n("da","systems_of_equations","Системы уравнений","Теңдеулер жүйесі","Systems of equations","Используй уравнения с двумя переменными совместно.","Екі айнымалысы бар теңдеулерді бірге қолдан.","Combine equations with two variables.")
        )),
        new RouteSpec("english",new Text("Английский: формы прошедшего","Ағылшын тілі: өткен шақ","English: past time"),List.of(
            n("ef","past_simple","Past Simple","Past Simple","Past Simple","Начни с завершённых событий.","Аяқталған оқиғалардан баста.","Start with completed past events."),
            n("ef","past_simple_negative","Past Simple Negative","Past Simple Negative","Past Simple Negative","Используй знакомое прошедшее время в отрицании.","Таныс өткен шақты болымсыз түрде қолдан.","Use familiar past tense in negatives."),
            n("ef","past_perfect","Past Perfect","Past Perfect","Past Perfect","Сопоставь два момента в прошлом.","Өткен шақтағы екі сәтті салыстыр.","Relate two past events."),
            n("ef","third_conditional","Third Conditional","Third Conditional","Third Conditional","Примени Past Perfect в воображаемом прошлом условии.","Past Perfect-ті іске аспаған өткен шартта қолдан.","Apply past perfect to an unreal past condition.")
        )),
        new RouteSpec("cs",new Text("Информатика: от переменных к алгоритмам","Информатика: айнымалылардан алгоритмдерге","Computer science: variables to algorithms"),List.of(
            n("cs","variables","Переменные","Айнымалылар","Variables","Начни с хранения и изменения значений.","Мәндерді сақтау мен өзгертуден баста.","Start with storing and updating values."),
            n("cs","conditionals","Условия","Шарттар","Conditionals","Сравнивай значения и выбирай ветку.","Мәндерді салыстыр және тармақты таңда.","Compare values and choose a branch."),
            n("cs","loops","Циклы","Циклдер","Loops","Используй условия для повторения действий.","Әрекетті қайталау үшін шарттарды қолдан.","Use conditions to repeat operations."),
            n("cs","loop_accumulator","Накопитель","Жинақтауыш","Loop accumulator","Обновляй значение на каждой итерации.","Әр айналымда мәнді жаңарт.","Update a value on each iteration.")
        ))
    );}
    public static Node next(List<Node> nodes){
        // Advisory order: first not-yet-demonstrated node with available new items;
        // if all items attempted, offer observed weak skill, never assert mastery.
        return nodes.stream().filter(n->n.evidence().attempted()<n.total()&&!n.state().equals("progress")).findFirst()
            .orElseGet(()->nodes.stream().filter(n->n.state().equals("practice")||n.state().equals("insufficient")).findFirst().orElse(null));
    }
    public List<Route> routes(UUID learner,String lang){
        Map<Key,MasteryService.SkillRow> byKey=new HashMap<>();
        for(var r:mastery.map(learner))byKey.put(new Key(r.bank(),r.skill()),r);
        return specs().stream().map(spec->{
            List<Node> nodes=spec.nodes().stream().map(n->{
                var r=Objects.requireNonNull(byKey.get(n.key()));
                return new Node(r.bank(),r.skill(),n.title().in(lang),n.reason().in(lang),r.total(),r.nextNumber(),r.evidence());
            }).toList();
            return new Route(spec.id(),spec.title().in(lang),nodes,next(nodes));
        }).toList();
    }
}
