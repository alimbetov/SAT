/* DESIGN-R3: curated visual anchors; never infer a diagram from arbitrary question text. */
function academyMemoryDiagram(host,id,lang){
 const diagrams={
  "R13-EF-007":[["I / You / We / They","work","ru:Начальная форма|kk:Негізгі түр|en:Base form"],["He / She / It","works","ru:Проверь окончание|kk:Жалғауды тексер|en:Check the ending"]],
  "R13-EF-023":[["1","had started","ru:Раннее событие|kk:Ертерек оқиға|en:Earlier event"],["2","arrived","ru:Поздняя точка прошлого|kk:Кейінгі өткен сәт|en:Later past reference"]],
  "R13-EF-096":[["a few","coins / minutes","ru:Можно сосчитать|kk:Санауға болады|en:Countable"],["a little","water / time","ru:Неисчисляемые|kk:Саналмайтын|en:Uncountable"]],
  "R13-EF-001":[["a university","/j/","ru:Согласный звук|kk:Дауыссыз дыбыс|en:Consonant sound"],["an hour","/aʊ/","ru:Гласный звук|kk:Дауысты дыбыс|en:Vowel sound"]],
  "R13-EF-011":[["BE","am / is / are","ru:Согласование|kk:Бастауышпен қиысу|en:Subject agreement"],["ING","is climbing","ru:Действие в процессе|kk:Жүріп жатқан әрекет|en:Activity in progress"]],
  "R13-EF-035":[["IF","had checked","ru:Несбывшееся условие|kk:Орындалмаған шарт|en:Unreal past condition"],["RESULT","would have found","ru:Воображаемый результат|kk:Елестетілген нәтиже|en:Imagined past result"]],
  "R13-EF-074":[["How often?","twice a month","ru:Частота|kk:Жиілік|en:Frequency"],["How long?","ten minutes","ru:Длительность|kk:Ұзақтық|en:Duration"],["How far?","five kilometres","ru:Расстояние|kk:Қашықтық|en:Distance"]],
  "R13-EF-077":[["I","am","ru:Первое лицо|kk:Бірінші жақ|en:First person"],["He / She / It","is","ru:Третье лицо, ед. число|kk:Үшінші жақ, жекеше|en:Third-person singular"],["You / We / They","are","ru:Форма для you и множественного числа|kk:You және көпше түр|en:You and plural subjects"]],
  "R13-EF-079":[["Past","went","ru:Утвердительная форма|kk:Болымды түр|en:Affirmative form"],["Negative","did not + go","ru:DID несёт прошедшее время|kk:DID өткен шақты білдіреді|en:DID carries past tense"]],
  "R13-EF-081":[["Preposition","interested in","ru:Предлог|kk:Септеулік|en:Preposition"],["Activity","learning","ru:Действие как дополнение|kk:Әрекет толықтауыш ретінде|en:Activity as complement"]],
  "R13-EF-082":[["who","the person who spoke","ru:Человек|kk:Адам|en:Person"],["whose","the writer whose book won","ru:Принадлежность|kk:Меншіктілік|en:Possession"],["where","the room where we work","ru:Место события|kk:Оқиға орны|en:Event location"],["which","the room which needs repair","ru:Место как подлежащее|kk:Орын бастауыш ретінде|en:Place as subject"]],
  "R13-EF-087":[["mustn't","You mustn't enter.","ru:Запрещено|kk:Тыйым салынған|en:Prohibited"],["don't have to","You don't have to enter.","ru:Не обязательно|kk:Міндетті емес|en:Not required"]],
  "R13-EF-089":[["my + noun","my jacket","ru:Перед существительным|kk:Зат есім алдында|en:Before a noun"],["mine","The jacket is mine.","ru:Заменяет именную группу|kk:Зат есім тіркесін алмастырады|en:Replaces a noun phrase"]],
  "R13-EF-092":[["1","first","ru:Первое место|kk:Бірінші орын|en:First place"],["2","second","ru:Второе место|kk:Екінші орын|en:Second place"],["3","third","ru:Третье место|kk:Үшінші орын|en:Third place"]],
  "R13-EF-100":[["Statement","The train leaves.","ru:Утверждение|kk:Болымды сөйлем|en:Positive statement"],["Tag","doesn't it?","ru:Обычный вопрос на подтверждение|kk:Растау сұрағы|en:Ordinary confirmation tag"]],
  "R13-EF-101":[["HAVE / HAS","have","ru:Перфект и согласование|kk:Перфект және қиысу|en:Perfect and agreement"],["BEEN","been","ru:Пассив|kk:Ырықсыз етіс|en:Passive marker"],["V3","repaired","ru:Основное действие|kk:Негізгі әрекет|en:Main action"]],
  "R13-EF-104":[["IF + subject + HAD","If I had known","ru:Обычный порядок|kk:Қалыпты сөз тәртібі|en:Ordinary order"],["HAD + subject + V3","Had I known","ru:Формальная инверсия|kk:Ресми инверсия|en:Formal inversion"]],
  "R13-RW-061":[["Evidence","measured noise levels","ru:Наблюдение|kk:Бақылау|en:Observation"],["Limit","source not measured","ru:Причина не установлена|kk:Себеп анықталмаған|en:Cause not established"]],
  "R13-RW-064":[["Complete clause","The team made one change","ru:Самостоятельное предложение|kk:Толық сөйлем|en:Independent clause"],[":","it moved the test indoors","ru:Уточнение|kk:Нақтылау|en:Specification"]],
  "R13-EF-099":[["stop + -ing","stopped reading","ru:Прекратить действие|kk:Әрекетті тоқтату|en:Cease the activity"],["stop + to","stopped to read","ru:Остановиться ради цели|kk:Мақсат үшін кідіру|en:Pause for a purpose"]]
 };
 if(!host||!diagrams[id])return;
 host.replaceChildren();host.className="ka-diagram";host.setAttribute("role","group");
 const names={ru:"Визуальная опора",kk:"Көрнекі тірек",en:"Visual memory anchor"};host.setAttribute("aria-label",names[lang]||names.en);
 for(const [heading,example,translations] of diagrams[id]){
  const cell=document.createElement("div");cell.className="ka-diagram-cell";
  const title=document.createElement("strong");title.textContent=heading;
  const sample=document.createElement("span");sample.textContent=example;
  const label=document.createElement("small");const parts=translations.split("|");label.textContent=(parts.find(v=>v.startsWith(lang+":"))||parts.find(v=>v.startsWith("en:"))).split(":").slice(1).join(":");
  cell.append(title,sample,label);host.append(cell);
 }
}
function academyRecallFocus(memory,recall){
 if(!memory||!recall)return;
 recall.addEventListener("toggle",()=>{if(recall.open)memory.open=false;});
 memory.addEventListener("toggle",()=>{if(memory.open)recall.open=false;});
}
(() => {const memory=document.getElementById("memoryAnchor"),recall=document.getElementById("activeRecall");if(memory)academyMemoryDiagram(document.getElementById("memoryDiagram"),memory.dataset.question,document.documentElement.lang);academyRecallFocus(memory,recall);})();
