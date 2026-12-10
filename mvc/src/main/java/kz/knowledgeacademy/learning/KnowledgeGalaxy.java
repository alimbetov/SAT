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
        )),
        new RouteSpec("math-numbers",new Text("Числа и выражения","Сандар мен өрнектер","Numbers and expressions"),List.of(
            n("fm","integers","Целые числа","Бүтін сандар","Integers","Знаки чисел","Сан таңбалары","Signed numbers"),
            n("fm","order_operations","Порядок действий","Амалдар реті","Order of operations","Порядок вычислений","Есептеу реті","Order of calculation"),
            n("fm","expressions","Выражения","Өрнектер","Expressions","Запись вычислений буквами","Есептеуді әріппен жазу","Represent calculations symbolically"),
            n("da","linear_equations","Линейные уравнения","Сызықтық теңдеулер","Linear equations","Решение относительно неизвестного","Белгісізді табу","Solve for an unknown")
        )),
        new RouteSpec("math-rates",new Text("Отношения и проценты","Қатынастар мен пайыздар","Ratios and percentages"),List.of(
            n("fm","ratios","Отношения","Қатынастар","Ratios","Сравнение величин","Шамаларды салыстыру","Compare quantities"),
            n("fm","rates","Удельные величины","Бірлікке шаққандағы шамалар","Rates","Отношение разных единиц","Әртүрлі бірлік қатынасы","Relate different units"),
            n("fm","percent","Проценты","Пайыздар","Percent","Доля от ста","Жүзден үлес","Parts per hundred"),
            n("dp","percentages","Процентные задачи","Пайыздық есептер","Percentage problems","Применение процентов","Пайызды қолдану","Apply percentages")
        )),
        new RouteSpec("math-geometry",new Text("Геометрические модели","Геометриялық модельдер","Geometry models"),List.of(
            n("fm","geometry","Основы геометрии","Геометрия негіздері","Geometry basics","Фигуры и измерения","Фигуралар мен өлшемдер","Shapes and measurements"),
            n("fm","coordinates","Координаты","Координаталар","Coordinates","Положение точек","Нүктелердің орны","Locate points"),
            n("dg","lines_angles_triangles","Прямые и углы","Түзулер мен бұрыштар","Lines and angles","Свойства треугольников","Үшбұрыш қасиеттері","Triangle properties"),
            n("dg","right_triangles_trigonometry","Прямоугольные треугольники","Тікбұрышты үшбұрыштар","Right triangles","Отношения сторон и углов","Қабырғалар мен бұрыштар қатынасы","Relate sides and angles")
        )),
        new RouteSpec("math-advanced",new Text("Алгебраические модели","Алгебралық модельдер","Algebraic models"),List.of(
            n("dv","equivalent_expressions","Эквивалентные выражения","Мәндес өрнектер","Equivalent expressions","Преобразования без изменения значения","Мәнін өзгертпей түрлендіру","Preserve value under transformations"),
            n("dv","quadratics","Квадратные уравнения","Квадрат теңдеулер","Quadratics","Корни и форма выражения","Түбірлер мен өрнек түрі","Roots and expression form"),
            n("dv","polynomial_functions","Полиномы","Көпмүшелер","Polynomials","Расширение алгебраических моделей","Алгебралық модельдерді кеңейту","Extend algebraic models"),
            n("dv","rational_expressions_equations","Рациональные выражения","Рационал өрнектер","Rational expressions","Учитывай область определения","Анықталу облысын ескер","Track domain restrictions")
        )),
        new RouteSpec("english-present",new Text("Английский: настоящее время","Ағылшын тілі: осы шақ","English: present time"),List.of(
            n("ef","to_be","To be","To be","To be","Формы am/is/are","Am/is/are түрлері","Forms of be"),
            n("ef","present_simple","Present Simple","Present Simple","Present Simple","Регулярные действия","Тұрақты әрекеттер","Regular actions"),
            n("ef","present_simple_negative","Present Simple Negative","Present Simple Negative","Present Simple Negative","Отрицание с do/does","Do/does арқылы болымсыздық","Negation with do/does"),
            n("ef","present_simple_question","Present Simple Questions","Present Simple Questions","Present Simple Questions","Вопросительный порядок","Сұраулы сөз тәртібі","Question word order")
        )),
        new RouteSpec("english-nouns",new Text("Английский: существительные и количество","Ағылшын тілі: зат есім мен мөлшер","English: nouns and quantity"),List.of(
            n("ef","articles","Артикли","Артикльдер","Articles","Выбор a/an/the","A/an/the таңдау","Choose articles"),
            n("ef","countability","Исчисляемость","Саналатын зат есімдер","Countability","Различай типы существительных","Зат есім түрлерін ажырат","Distinguish noun types"),
            n("ef","quantifiers_uncountable","Меры количества","Мөлшер сөздері","Quantifiers","Количество неисчисляемого","Саналмайтын зат мөлшері","Quantify uncountable nouns"),
            n("ef","few_little","A few / A little","A few / A little","A few / A little","Сравни исчисляемое и неисчисляемое","Саналатын мен саналмайтынды салыстыр","Compare countable and uncountable")
        )),
        new RouteSpec("english-aspect",new Text("Английский: процесс и результат","Ағылшын тілі: үдеріс пен нәтиже","English: activity and result"),List.of(
            n("ef","present_continuous","Present Continuous","Present Continuous","Present Continuous","Действие в процессе","Жүріп жатқан әрекет","Activity in progress"),
            n("ef","present_perfect","Present Perfect","Present Perfect","Present Perfect","Связь с настоящим","Осы шақпен байланыс","Connection to now"),
            n("ef","present_perfect_since","Since / For","Since / For","Since / For","Начало и длительность","Басталу мен ұзақтық","Starting point and duration"),
            n("ef","present_perfect_continuous","Present Perfect Continuous","Present Perfect Continuous","Present Perfect Continuous","Длительная активность","Ұзақ әрекет","Continuing activity")
        )),
        new RouteSpec("english-evidence",new Text("SAT: смысл и доказательства","SAT: мағына мен дәлелдер","SAT: meaning and evidence"),List.of(
            n("rw","central","Главная мысль","Негізгі ой","Central idea","Обобщи текст","Мәтінді жинақта","Summarize the text"),
            n("rw","inference","Выводы","Қорытындылар","Inference","Не выходи за данные","Дерек шегінен шықпа","Stay within the evidence"),
            n("rw","textual_evidence","Текстовые доказательства","Мәтіндік дәлелдер","Textual evidence","Сопоставь утверждение и цитату","Тұжырым мен дәйексөзді салыстыр","Match claim to text"),
            n("rw","quantitative_evidence","Числовые доказательства","Сандық дәлелдер","Quantitative evidence","Проверяй числовое обоснование","Сандық негізді тексер","Check numerical support")
        )),
        new RouteSpec("cs-binary",new Text("Информатика: представление данных","Информатика: деректерді ұсыну","CS: data representation"),List.of(
            n("cs","information_units","Единицы информации","Ақпарат бірліктері","Information units","Биты и байты","Биттер мен байттар","Bits and bytes"),
            n("cs","binary","Двоичная система","Екілік жүйе","Binary","Позиционная запись","Разрядтық жазу","Positional representation"),
            n("cs","binary_addition","Двоичное сложение","Екілік қосу","Binary addition","Перенос разряда","Разрядты тасымалдау","Carry between positions"),
            n("cs","hexadecimal","Шестнадцатеричная система","Он алтылық жүйе","Hexadecimal","Группировка битов","Биттерді топтау","Group binary digits")
        )),
        new RouteSpec("cs-collections",new Text("Информатика: последовательности","Информатика: тізбектер","CS: sequences"),List.of(
            n("cs","lists","Списки","Тізімдер","Lists","Хранение последовательности","Тізбекті сақтау","Store sequences"),
            n("cs","list_mutation","Изменение списков","Тізімді өзгерту","List mutation","Изменение элементов","Элементтерді өзгерту","Change elements"),
            n("cs","python_list_alias","Ссылки на списки","Тізім сілтемелері","List aliasing","Общий объект и несколько имён","Ортақ объект пен бірнеше атау","Shared object and multiple names"),
            n("cs","string_slicing","Срезы строк","Жол тілімдері","String slicing","Индексы и границы последовательности","Тізбек индекстері мен шекаралары","Sequence indices and boundaries")
        )),
        new RouteSpec("cs-spreadsheets",new Text("Информатика: электронные таблицы","Информатика: электрондық кестелер","CS: spreadsheets"),List.of(
            n("cs","spreadsheets","Электронные таблицы","Электрондық кестелер","Spreadsheets","Ячейки и формулы","Ұяшықтар мен формулалар","Cells and formulas"),
            n("cs","spreadsheet_relative_reference","Относительные ссылки","Салыстырмалы сілтемелер","Relative references","Копирование формулы","Формуланы көшіру","Copy formulas"),
            n("cs","spreadsheet_absolute_reference","Абсолютные ссылки","Абсолютті сілтемелер","Absolute references","Фиксация адреса","Мекенжайды бекіту","Fix an address"),
            n("cs","spreadsheet_mixed_reference","Смешанные ссылки","Аралас сілтемелер","Mixed references","Фиксация строки или столбца","Жолды не бағанды бекіту","Fix row or column")
        )),
        new RouteSpec("cs-sql",new Text("Информатика: базы данных","Информатика: дерекқорлар","CS: databases"),List.of(
            n("cs","databases","Базы данных","Дерекқорлар","Databases","Таблицы и записи","Кестелер мен жазбалар","Tables and records"),
            n("cs","sql","SQL","SQL","SQL","Выборка данных","Деректерді таңдау","Query data"),
            n("cs","sql_where_and","WHERE / AND","WHERE / AND","WHERE / AND","Условия фильтрации","Сүзгі шарттары","Filter conditions"),
            n("cs","sql_aggregation","Агрегация SQL","SQL агрегаттау","SQL aggregation","Обобщение выбранных данных","Таңдалған деректі жинақтау","Summarize selected rows")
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
