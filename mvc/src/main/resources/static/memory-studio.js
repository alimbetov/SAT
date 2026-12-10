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
  "R13-EF-073":[["one sheep","three sheep","ru:Форма не меняется|kk:Түрі өзгермейді|en:Unchanged plural"],["one dog","three dogs","ru:Обычное окончание|kk:Қалыпты жалғау|en:Regular ending"]],
  "R13-EF-075":[["have been reading","all morning","ru:Акцент на процессе|kk:Үдеріске екпін|en:Activity focus"],["have read","the whole book","ru:Акцент на результате|kk:Нәтижеге екпін|en:Result focus"]],
  "R13-EF-076":[["Neutral","The alarm stopped at noon.","ru:Нейтральное сообщение|kk:Бейтарап хабар|en:Neutral statement"],["IT + BE + FOCUS + THAT","It was at noon that the alarm stopped.","ru:Выделено время|kk:Мезгіл ерекшеленген|en:Time in focus"]],
  "R13-EF-080":[["early","8:00","ru:Исходная форма|kk:Бастапқы түр|en:Base form"],["earlier","7:50","ru:Сравнение двух моментов|kk:Екі мезгілді салыстыру|en:Comparison"],["earliest","7:30","ru:Самый ранний в группе|kk:Топтағы ең ерте|en:Earliest in group"]],
  "R13-EF-083":[["1 · Having checked","the data","ru:Сначала завершённая проверка|kk:Алдымен аяқталған тексеру|en:Prior completed action"],["2 · the analyst wrote","the summary","ru:Тот же исполнитель|kk:Сол әрекет иесі|en:Same subject"]],
  "R13-EF-084":[["However carefully","you plan, problems may arise.","ru:Независимо от степени|kk:Дәрежеге қарамастан|en:No matter how"],["However,","the plan failed.","ru:Связка контраста|kk:Қарсылық байланысы|en:Contrast connector"]],
  "R13-EF-085":[["There are","some pencils.","ru:Обычное утверждение|kk:Қалыпты болымды сөйлем|en:Ordinary affirmative"],["There aren't","any pencils.","ru:Обычное отрицание|kk:Қалыпты болымсыз сөйлем|en:Ordinary negative"]],
  "R13-EF-086":[["WHAT","explain the rule","ru:Что объясняем|kk:Нені түсіндіреміз|en:Thing explained"],["TO WHOM","to the visitors","ru:Кому объясняем|kk:Кімге түсіндіреміз|en:Recipient"]],
  "R13-EF-088":[["TO HAVE","earlier event","ru:Предшествование|kk:Бұрын болған оқиға|en:Prior event"],["BEEN + V3","been destroyed","ru:Пассивное действие|kk:Ырықсыз әрекет|en:Passive action"]],
  "R13-EF-090":[["WHERE","at the station","ru:Место|kk:Орын|en:Place"],["WHEN","at noon","ru:Время|kk:Уақыт|en:Time"],["WHO / WHY","a friend / because...","ru:Лицо или причина|kk:Адам не себеп|en:Person or reason"]],
  "R13-EF-091":[["box","one box","ru:Единственное число|kk:Жекеше|en:Singular"],["boxes","two boxes","ru:После x добавляется -es|kk:X-тен кейін -es жалғанады|en:Add -es after x"]],
  "R13-EF-093":[["BY + transport","by train","ru:Способ поездки|kk:Жол жүру тәсілі|en:Means of travel"],["ON FOOT","walk to school","ru:Устойчивое исключение|kk:Тұрақты ерекшелік|en:Fixed exception"]],
  "R13-EF-094":[["careful","a careful driver","ru:Описывает человека|kk:Адамды сипаттайды|en:Describes a person"],["carefully","drives carefully","ru:Описывает действие|kk:Әрекетті сипаттайды|en:Describes an action"]],
  "R13-EF-095":[["V1","find / buy","ru:Начальная форма|kk:Негізгі түр|en:Base form"],["V2","found / bought","ru:Прошедшее время|kk:Өткен шақ|en:Past"],["V3","found / bought","ru:Причастие|kk:Есімше|en:Past participle"]],
  "R13-EF-097":[["NOW","dark clouds","ru:Наблюдаемый признак|kk:Байқалған белгі|en:Present evidence"],["NEXT","It is going to rain.","ru:Прогноз|kk:Болжам|en:Prediction"]],
  "R13-EF-098":[["Today","have to wear a badge","ru:Обязанность сейчас|kk:Қазіргі міндет|en:Present obligation"],["Yesterday","had to wear a badge","ru:Обязанность в прошлом|kk:Өткен міндет|en:Past obligation"]],
  "R13-EF-102":[["adjective + enough","strong enough to lift","ru:Достаточное качество|kk:Жеткілікті қасиет|en:Sufficient quality"],["enough + noun","enough time to finish","ru:Достаточное количество|kk:Жеткілікті мөлшер|en:Sufficient quantity"]],
  "R13-EF-103":[["BOTH","1 + 1","ru:Оба|kk:Екеуі де|en:Both"],["NEITHER","0 + 0","ru:Ни один из двух|kk:Екеуі де емес|en:Neither"]],
  "R13-EF-105":[["Action happened","I paid.","ru:Действие выполнено|kk:Әрекет орындалды|en:Completed action"],["Not necessary","I needn't have paid.","ru:Действие было лишним|kk:Әрекет қажет болмады|en:Unnecessary action"]],
  "R13-EF-106":[["preposition + WHICH","the method with which we work","ru:Предмет|kk:Зат|en:Thing"],["preposition + WHOM","the colleague with whom we work","ru:Человек|kk:Адам|en:Person"]],
  "R13-EF-107":[["the thing that","The thing that matters","ru:Два компонента|kk:Екі бөлік|en:Two components"],["WHAT","What matters is accuracy.","ru:Единая конструкция|kk:Біртұтас құрылым|en:Fused relative"]],
  "R13-EF-108":[["Not only + DID","Not only did it save energy","ru:Инверсия в начале|kk:Бастапқы инверсия|en:Fronted inversion"],["BUT ALSO","but it also reduced noise.","ru:Добавление|kk:Қосымша ой|en:Addition"]],
  "R13-RW-001":[["Details","science / poetry / mathematics / history","ru:Подтверждающие примеры|kk:Растайтын мысалдар|en:Supporting details"],["Main idea","gardens support multiple subjects","ru:Обобщение без домыслов|kk:Дәлелсіз қоспасыз жинақтау|en:Supported summary"]],
  "R13-RW-062":[["Original","essential arguments + repetitions","ru:Полный текст|kk:Толық мәтін|en:Original text"],["Condensed","essential arguments","ru:Смысл сохранён|kk:Мағына сақталған|en:Core preserved"]],
  "R13-RW-063":[["Cause","order canceled","ru:Причина|kk:Себеп|en:Cause"],["Consequently","maps downloaded","ru:Следствие|kk:Салдар|en:Effect"]],
  "R13-RW-067":[["Criterion 1","total output","ru:Суммарный результат|kk:Жалпы нәтиже|en:Total output"],["Criterion 2","output per unit","ru:Удельный результат|kk:Бірлікке нәтиже|en:Rate"]],
  "R13-RW-072":[["YES","shared point","ru:Согласие|kk:Келісім|en:Agreement"],["BUT","qualification","ru:Ограничение согласия|kk:Келісімнің шектеуі|en:Qualification"]],
  "R13-RW-081":[["Complete + complete","A; B.","ru:Точка с запятой|kk:Нүктелі үтір|en:Semicolon"],["Complete + complete","A. B.","ru:Два предложения|kk:Екі сөйлем|en:Two sentences"],["Comma alone","A, B.","ru:Ошибка в обычной прозе|kk:Қалыпты мәтінде қате|en:Comma splice"]],
  "R13-RW-087":[["10 / 20","50%","ru:Исходная доля|kk:Бастапқы үлес|en:Original share"],["20 / 40","50%","ru:Количество выросло, доля та же|kk:Сан өсті, үлес сол күйінде|en:Count rose, share unchanged"]],
  "R13-RW-106":[["Original","100","ru:Исходное значение|kk:Бастапқы мән|en:Baseline"],["New","80","ru:Новое значение|kk:Жаңа мән|en:New value"],["Reduction","(100 − 80) / 100 = 20%","ru:Делим на исходное|kk:Бастапқы мәнге бөлеміз|en:Divide by original"]],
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
/* DESIGN-R5.1A: explicit device-local recall draft, not evidence or scheduling. */
function academyRecallDraft(recall,scope,id,lang,storage){
 if(!recall||!scope||!id)return;
 const draft=recall.querySelector("#recallDraft");if(!draft)return;
 const labels={ru:["Сохранить на этом устройстве","Удалить черновик","Черновик сохранён на этом устройстве.","Черновик удалён.","Хранилище недоступно.","Черновик не влияет на оценку. Не вводи личные данные."],kk:["Осы құрылғыда сақтау","Жобаны өшіру","Жоба осы құрылғыда сақталды.","Жоба өшірілді.","Сақтау орны қолжетімсіз.","Жоба бағаға әсер етпейді. Жеке дерек енгізбе."],en:["Save on this device","Delete draft","Draft saved on this device.","Draft deleted.","Storage unavailable.","Draft is ungraded. Do not enter personal information."]}[lang]||[];
 if(!labels.length)return;
 draft.maxLength=2000;
 const key="academy-recall/v1/"+encodeURIComponent(scope)+"/"+encodeURIComponent(id)+"/"+lang;
 const box=document.createElement("div");box.className="ka-recall-actions";
 const save=document.createElement("button"),clear=document.createElement("button"),status=document.createElement("p"),notice=document.createElement("small");
 save.type=clear.type="button";save.textContent=labels[0];clear.textContent=labels[1];status.setAttribute("role","status");notice.textContent=labels[5];
 box.append(save,clear);recall.append(box,status,notice);
 try{draft.value=(storage.get(key)||"").slice(0,2000);if(draft.value)status.textContent=labels[2];}catch(e){status.textContent=labels[4];}
 save.addEventListener("click",()=>{try{if(draft.value.trim()){storage.set(key,draft.value.slice(0,2000));status.textContent=labels[2];}else{storage.remove(key);status.textContent=labels[3];}}catch(e){status.textContent=labels[4];}});
 clear.addEventListener("click",()=>{try{storage.remove(key);draft.value="";status.textContent=labels[3];}catch(e){status.textContent=labels[4];}});
 draft.addEventListener("input",()=>{status.textContent="";});
}
(() => {const memory=document.getElementById("memoryAnchor"),recall=document.getElementById("activeRecall"),result=document.getElementById("result");if(memory)academyMemoryDiagram(document.getElementById("memoryDiagram"),memory.dataset.question,document.documentElement.lang);academyRecallFocus(memory,recall);if(result&&recall)academyRecallDraft(recall,"mvc/"+result.dataset.scope,result.dataset.question,document.documentElement.lang,{get:k=>localStorage.getItem(k),set:(k,v)=>localStorage.setItem(k,v),remove:k=>localStorage.removeItem(k)});})();
