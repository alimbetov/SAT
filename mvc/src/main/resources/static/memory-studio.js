/* DESIGN-R3: curated visual anchors; never infer a diagram from arbitrary question text. */
function academyMemoryDiagram(host,id,lang){
 const diagrams={
  "R13-EF-007":[["I / You / We / They","work","ru:Начальная форма|kk:Негізгі түр|en:Base form"],["He / She / It","works","ru:Проверь окончание|kk:Жалғауды тексер|en:Check the ending"]],
  "R13-EF-023":[["1","had started","ru:Раннее событие|kk:Ертерек оқиға|en:Earlier event"],["2","arrived","ru:Поздняя точка прошлого|kk:Кейінгі өткен сәт|en:Later past reference"]],
  "R13-EF-096":[["a few","coins / minutes","ru:Можно сосчитать|kk:Санауға болады|en:Countable"],["a little","water / time","ru:Неисчисляемые|kk:Саналмайтын|en:Uncountable"]],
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
}
(() => {const memory=document.getElementById("memoryAnchor"),recall=document.getElementById("activeRecall");if(memory)academyMemoryDiagram(document.getElementById("memoryDiagram"),memory.dataset.question,document.documentElement.lang);academyRecallFocus(memory,recall);})();
