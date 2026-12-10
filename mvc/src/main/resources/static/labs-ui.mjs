import {equation,quadratic,triangle,diceProbability,stats,bubbleFrames,binaryFrames,structureStep,fractionModel,guidedEquation,regression} from "./labs-model.mjs";
const lang=document.documentElement.lang;
const tr=(ru,kk,en)=>lang==="kk"?kk:lang==="en"?en:ru;
const root=document.getElementById("labs"),fmt=n=>Number(n.toFixed(3)).toString();
const el=(tag,text,parent)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(parent)parent.append(n);return n;};
const panel=(title,description)=>{const s=el("section",undefined,root);s.className="lab-panel panel";el("h2",title,s);el("p",description,s);return s;};
function slider(parent,label,min,max,value,step,changed){
 const l=el("label",undefined,parent),title=el("span",label+" = "+value,l),n=el("input",undefined,l);n.type="range";n.min=min;n.max=max;n.step=step;n.value=value;n.addEventListener("input",()=>{title.textContent=label+" = "+n.value;changed();});return n;
}
const output=p=>{const n=el("p",undefined,p);n.className="lab-output";n.setAttribute("aria-live","polite");return n;};
function svg(p){const n=document.createElementNS("http://www.w3.org/2000/svg","svg");n.setAttribute("viewBox","0 0 320 200");n.setAttribute("role","img");p.append(n);return n;}
function shape(s,tag,attrs){const n=document.createElementNS("http://www.w3.org/2000/svg",tag);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,String(v));s.append(n);return n;}
function line(s,x1,y1,x2,y2,stroke="#777"){return shape(s,"line",{x1,y1,x2,y2,stroke,"stroke-width":1.5});}
const algebra=panel(tr("Линейное уравнение","Сызықтық теңдеу","Linear equation"),tr("Измени коэффициенты ax+b=c.","ax+b=c коэффициенттерін өзгерт.","Change the coefficients of ax+b=c."));
let av,bv,cv;const ao=output(algebra);
function drawAlgebra(){const a=+av.value,b=+bv.value,c=+cv.value,r=equation(a,b,c);ao.textContent="("+a+")x + ("+b+") = "+c+" → "+(r.kind==="one"?"x = "+fmt(r.x):r.kind==="all"?tr("любое x","кез келген x","all x"):tr("нет решений","шешімі жоқ","no solution"));}
av=slider(algebra,"a",-8,8,3,1,drawAlgebra);bv=slider(algebra,"b",-12,12,4,1,drawAlgebra);cv=slider(algebra,"c",-24,24,19,1,drawAlgebra);drawAlgebra();
const graph=panel(tr("Квадратичная функция","Квадраттық функция","Quadratic function"),"y = ax² + bx + c");graph.id="quadraticLab";
const gs=svg(graph),go=output(graph);let ga,gb,gc;
function drawGraph(){const a=+ga.value,b=+gb.value,c=+gc.value,q=quadratic(a,b,c);gs.replaceChildren();
 gs.setAttribute("aria-label","y = "+a+"x² + "+b+"x + "+c);
 const defs=shape(gs,"defs",{}),clip=shape(defs,"clipPath",{id:"plotClip"});shape(clip,"rect",{x:10,y:10,width:300,height:180});
 for(let x=-5;x<=5;x++){line(gs,160+x*30,10,160+x*30,190,x===0?"#777":"#8883");if(x!==0){const label=shape(gs,"text",{x:160+x*30,y:113,"font-size":9,"text-anchor":"middle",fill:"currentColor"});label.textContent=String(x);}}
 for(let y=-8;y<=8;y+=2){line(gs,10,100-y*10,310,100-y*10,y===0?"#777":"#8883");const label=shape(gs,"text",{x:164,y:97-y*10,"font-size":9,fill:"currentColor"});label.textContent=String(y);}
 let d="";for(let i=0;i<=200;i++){const x=-5+i*.05,y=a*x*x+b*x+c;d+=(i?" L":"M")+(160+x*30)+" "+(100-y*10);}
 shape(gs,"path",{d,stroke:"#5489bd","stroke-width":2.5,fill:"none","clip-path":"url(#plotClip)"});
 go.textContent=a===0?tr("Линейная или постоянная функция","Сызықтық не тұрақты функция","Linear or constant function"):"D = "+fmt(q.d)+" · "+tr("вершина","төбе","vertex")+" ("+fmt(q.vertex.x)+", "+fmt(q.vertex.y)+")";
}
ga=slider(graph,"a",-3,3,1,.5,drawGraph);gb=slider(graph,"b",-6,6,0,1,drawGraph);gc=slider(graph,"c",-8,8,-4,1,drawGraph);drawGraph();
const geo=panel(tr("Прямоугольный треугольник","Тікбұрышты үшбұрыш","Right triangle"),tr("Измени гипотенузу и угол.","Гипотенуза мен бұрышты өзгерт.","Change hypotenuse and angle."));geo.id="triangleLab";const ts=svg(geo),to=output(geo);let th,ta;
function drawTriangle(){const h=+th.value,angle=+ta.value,t=triangle(h,angle),scale=150/h;ts.replaceChildren();ts.setAttribute("aria-label","h="+h+", angle="+angle+"°");
 shape(ts,"polygon",{points:"40,175 "+(40+t.adjacent*scale)+",175 "+(40+t.adjacent*scale)+","+(175-t.opposite*scale),fill:"#5489bd25",stroke:"#5489bd","stroke-width":2});
 to.textContent="θ = "+angle+"° · sin θ = "+fmt(t.opposite/h)+" · cos θ = "+fmt(t.adjacent/h)+" · S = "+fmt(t.area);}
th=slider(geo,"h",2,20,10,1,drawTriangle);ta=slider(geo,"θ°",5,85,30,1,drawTriangle);drawTriangle();
const prob=panel(tr("Вероятность: два кубика","Ықтималдық: екі текше","Probability: two dice"),tr("Выбери сумму. Все 36 исходов равновероятны.","Қосындыны таңда. 36 нәтиже тең ықтималды.","Choose a sum. All 36 outcomes are equally likely."));
const po=output(prob),cells=el("div",undefined,prob);cells.className="dice-grid";let target;
function drawDice(){const sum=+target.value,r=diceProbability(sum);cells.replaceChildren();for(let a=1;a<=6;a++)for(let b=1;b<=6;b++){const n=el("span",a+"+"+b,cells);if(a+b===sum){n.className="match";n.textContent+=" ✓";}}po.textContent="P = "+r.count+"/36 = "+fmt(r.count/36*100)+"%";}
target=slider(prob,tr("Сумма","Қосынды","Sum"),2,12,7,1,drawDice);drawDice();
const stat=panel(tr("Среднее и медиана","Орташа және медиана","Mean and median"),tr("Измени пять значений.","Бес мәнді өзгерт.","Change five values."));const so=output(stat),sl=[];
function drawStats(){const r=stats(sl.map(n=>+n.value));so.textContent=tr("Среднее","Орташа","Mean")+" = "+fmt(r.mean)+" · "+tr("Медиана","Медиана","Median")+" = "+fmt(r.median)+" · "+tr("Размах","Ауқым","Range")+" = "+r.range;}
[2,4,5,7,9].forEach((v,i)=>sl.push(slider(stat,"x"+(i+1),0,20,v,1,drawStats)));drawStats();
function button(p,text,action){const b=el("button",text,p);b.type="button";b.addEventListener("click",action);return b;}
function valuesView(p,values,active=[]){p.replaceChildren();values.forEach((v,i)=>{const n=el("span",String(v),p);if(active.includes(i)){n.className="active";n.setAttribute("aria-label",String(v)+" "+tr("выбран","таңдалған","selected"));}});}
function frameControls(p,frames,render){let index=0;const controls=el("div",undefined,p);controls.className="lab-controls";let back,next;function refresh(){render(frames[index],index,frames.length);back.disabled=index===0;next.disabled=index===frames.length-1;}
 back=button(controls,tr("Назад","Артқа","Back"),()=>{if(index>0)index--;refresh();});next=button(controls,tr("Шаг","Қадам","Step"),()=>{if(index<frames.length-1)index++;refresh();});button(controls,tr("Сначала","Басынан","Restart"),()=>{index=0;refresh();});refresh();return replacement=>{frames=replacement;index=0;refresh();};}

const reg=panel(tr("Линейная регрессия и остатки","Сызықтық регрессия және қалдықтар","Linear regression and residuals"),tr("Измени наклон и свободный член. Остаток = наблюдение − прогноз. Минимизируй сумму квадратов остатков.","Көлбеулік пен бос мүшені өзгерт. Қалдық = бақылау − болжам. Қалдық квадраттарының қосындысын азайт.","Adjust slope and intercept. Residual = observed − predicted. Minimize the sum of squared residuals."));
reg.id="regressionLab";
const rp=[[1,3],[2,6],[3,6],[4,10],[5,11],[6,14],[7,15]],rs=svg(reg),ro=output(reg);
let ra,rb,exact=null;
function drawRegression(){
 const a=exact?exact.slope:Number(ra.value),b=exact?exact.intercept:Number(rb.value),r=regression(rp,a,b);
 rs.replaceChildren();rs.setAttribute("aria-label",tr("Наблюдения, прямая и вертикальные остатки","Бақылаулар, түзу және тік қалдықтар","Observed points, fitted line and vertical residuals"));
 const X=x=>30+x*35,Y=y=>175-y*7;
 const defs=shape(rs,"defs",{}),clip=shape(defs,"clipPath",{id:"regressionClip"});shape(clip,"rect",{x:30,y:0,width:280,height:175});
 for(let x=0;x<=8;x++){line(rs,X(x),0,X(x),175,"#8883");shape(rs,"text",{x:X(x),y:188,"text-anchor":"middle","font-size":9,fill:"currentColor"}).textContent=x;}
 for(let y=0;y<=25;y+=5){line(rs,30,Y(y),310,Y(y),"#8883");shape(rs,"text",{x:24,y:Y(y)+3,"text-anchor":"end","font-size":9,fill:"currentColor"}).textContent=y;}
 const g=shape(rs,"g",{"clip-path":"url(#regressionClip)"});
 line(g,X(0),Y(b),X(8),Y(a*8+b),"#258267");
 for(const [x,y] of rp){shape(g,"line",{x1:X(x),y1:Y(y),x2:X(x),y2:Y(a*x+b),stroke:"#cb8b30","stroke-dasharray":"4 2","stroke-width":1.6});shape(g,"circle",{cx:X(x),cy:Y(y),r:4,fill:"#5489bd"});}
 ro.textContent="ŷ = "+fmt(a)+"x + ("+fmt(b)+") · SSE = "+fmt(r.sse)+" · RMSE = "+fmt(r.rmse);
}
const manualRegression=()=>{exact=null;drawRegression();};
ra=slider(reg,tr("Наклон","Көлбеулік","Slope"),0,4,2,.1,manualRegression);
rb=slider(reg,tr("Свободный член","Бос мүше","Intercept"),-3,7,1,.1,manualRegression);
ra.id="regressionSlope";rb.id="regressionIntercept";
button(reg,tr("Оптимальная прямая","Оңтайлы түзу","Least-squares line"),()=>{exact=regression(rp,0,0).best;drawRegression();});
el("p",tr("Оптимальная прямая вычисляется точно; любое движение ползунка возвращает ручной режим. Это учебная подгонка, не доказательство причинности.","Оңтайлы түзу дәл есептеледі; жүгірткіні жылжыту қол режиміне қайтарады. Бұл оқу сәйкестендіруі, себептілік дәлелі емес.","The best line is calculated without slider rounding; moving either slider returns to manual mode. Model fit is not causal evidence."),reg);
drawRegression();

const sort=panel("Bubble Sort",tr("Сравнивай соседние элементы и наблюдай обмены.","Көрші элементтерді салыстыр және ауыстыр.","Compare adjacent elements and observe swaps."));sort.id="bubbleSortLab";
const sv=el("div",undefined,sort);sv.className="array-values";const sout=output(sort);
const kinds={start:tr("Начало","Басы","Start"),compare:tr("Сравнение","Салыстыру","Compare"),swap:tr("Обмен","Ауыстыру","Swap"),keep:tr("Без обмена","Ауыстыру жоқ","Keep"),done:tr("Отсортировано","Сұрыпталды","Sorted"),found:tr("Найдено","Табылды","Found"),left:tr("Левая половина","Сол бөлік","Left half"),right:tr("Правая половина","Оң бөлік","Right half"),missing:tr("Не найдено","Табылмады","Not found")};
const changeSort=frameControls(sort,bubbleFrames([7,3,5,1,8]),(f,i,n)=>{valuesView(sv,f.values,f.pair);sout.textContent=(i+1)+"/"+n+" · "+kinds[f.kind];});
button(sort,tr("Другой массив","Басқа массив","New array"),()=>changeSort(bubbleFrames(Array.from({length:5},()=>Math.floor(Math.random()*20)))));
const search=panel("Binary Search",tr("Выбери число и исследуй половины массива.","Санды таңда және массив бөліктерін зертте.","Choose a target and explore array halves."));search.id="binarySearchLab";const arr=[1,4,7,10,13,16,19,22,25];const bv2=el("div",undefined,search);bv2.className="array-values";const bo=output(search);
let changeSearch;const starget=slider(search,tr("Цель","Мақсат","Target"),0,26,13,1,()=>changeSearch(binaryFrames(arr,+starget.value)));
changeSearch=frameControls(search,binaryFrames(arr,13),(f,i,n)=>{valuesView(bv2,arr,f.mid<0?[]:[f.mid]);bo.textContent=(i+1)+"/"+n+" · ["+f.lo+", "+f.hi+"] · "+kinds[f.kind];});
for(const kind of ["stack","queue"]){const p=panel(kind==="stack"?"Stack · LIFO":"Queue · FIFO",kind==="stack"?tr("Последний добавленный выходит первым.","Соңғы қосылған бірінші шығады.","Last in, first out."):tr("Первый добавленный выходит первым.","Бірінші қосылған бірінші шығады.","First in, first out."));
 let values=[];const view=el("div",undefined,p);view.className="array-values";const o=output(p),input=el("input",undefined,p);input.type="number";input.min=0;input.max=99;input.value=7;input.setAttribute("aria-label",tr("Значение","Мән","Value"));
 function apply(op){const r=structureStep(values,kind,op,input.value.trim()===""?NaN:Number(input.value));values=r.values;valuesView(view,values);o.textContent=r.kind==="removed"?tr("Извлечено: ","Алынды: ","Removed: ")+r.value:r.kind==="empty"?tr("Пусто","Бос","Empty"):r.kind==="invalid"?tr("Допустимо 0–99, максимум 8 элементов","0–99, ең көбі 8 элемент","Use 0–99, maximum 8 items"):tr("Добавлено","Қосылды","Added");}
 button(p,kind==="stack"?"push":"enqueue",()=>apply("add"));button(p,kind==="stack"?"pop":"dequeue",()=>apply("remove"));button(p,tr("Очистить","Тазалау","Clear"),()=>{values=[];valuesView(view,values);o.textContent="";});
}

function mountFractionLab(parent,lang,model){
 const tr=(ru,kk,en)=>lang==="kk"?kk:lang==="en"?en:ru;
 const el=(tag,text,host=parent)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;host.append(n);return n;};
 parent.replaceChildren();
 el("h2",tr("Дроби: четыре действия","Бөлшектер: төрт амал","Fractions: four operations"));
 el("p",tr("Изменяй дроби и раскрывай ход решения по шагам.","Бөлшектерді өзгертіп, шешімді қадамдап аш.","Change fractions and reveal the reasoning step by step."));
 const controls=el("div");const select=el("select",undefined,controls);select.setAttribute("aria-label",tr("Действие","Амал","Operation"));
 const ops=[["add","+"],["subtract","−"],["multiply","×"],["divide","÷"]];for(const [v,t] of ops){const o=el("option",t,select);o.value=v;}
 const nums=[3,4,1,8].map((v,i)=>{const label=el("label",["a","b","c","d"][i]+" ",controls);const input=el("input",undefined,label);input.type="number";input.min=i%2?1:0;input.max=12;input.step=1;input.value=v;input.style.width="4.5em";return input;});
 const visual=el("div"),out=el("div");out.setAttribute("aria-live","polite");const next=el("button",tr("Следующий шаг","Келесі қадам","Next step"));next.type="button";let stage=0;
 function draw(){
  visual.replaceChildren();out.replaceChildren();let [a,b,c,d]=nums.map(n=>n.value.trim()===""?NaN:Number(n.value)),op=select.value,r;
  try{r=model(a,b,c,d,op);}catch(e){el("p",tr("Используй целые числа: 1–12 для знаменателей, числитель от 0 до знаменателя.","Бүтін сандарды қолдан: бөлім 1–12, алым 0-ден бөлімге дейін.","Use integers: denominators 1–12, numerators 0 to denominator."),out);next.disabled=true;return;}
  function bar(n,m,label){const row=el("div",undefined,visual);el("span",label+" ",row);const svg=document.createElementNS("http://www.w3.org/2000/svg","svg");svg.setAttribute("viewBox","0 0 300 24");svg.setAttribute("role","img");svg.setAttribute("aria-label",label);svg.style.display="block";svg.style.width="100%";svg.style.maxHeight="32px";row.append(svg);for(let i=0;i<m;i++){const rect=document.createElementNS(svg.namespaceURI,"rect");for(const [k,v] of Object.entries({x:i*300/m+.5,y:2,width:Math.max(.5,300/m-1),height:20,fill:i<n?"#5489bd":"none",stroke:"currentColor","stroke-width":.6}))rect.setAttribute(k,String(v));svg.append(rect);}}
  bar(a,b,a+"/"+b);bar(c,d,c+"/"+d);
  if(r.kind==="undefined"){el("p",tr("На ноль делить нельзя: вторая дробь равна нулю.","Нөлге бөлуге болмайды: екінші бөлшек нөлге тең.","Division by zero is undefined: the second fraction is zero."),out);next.disabled=true;return;}
  const sign=ops.find(x=>x[0]===op)[1];el("p",a+"/"+b+" "+sign+" "+c+"/"+d,out);
  const steps=op==="add"||op==="subtract"?[
   tr("Найди общий знаменатель: НОК = ","Ортақ бөлім: ЕКОЕ = ","Find the common denominator: LCM = ")+r.common,
   r.left+"/"+r.common+" "+sign+" "+r.right+"/"+r.common+" = "+r.raw[0]+"/"+r.raw[1],
   tr("Сократи дробь: ","Бөлшекті қысқарт: ","Reduce the fraction: ")+r.n+"/"+r.d
  ]:op==="multiply"?[
   tr("Берём часть от части. Общий знаменатель не требуется.","Бөліктің бөлігін аламыз. Ортақ бөлім қажет емес.","Take a fraction of a fraction. No common denominator is needed."),
   "("+a+" × "+c+") / ("+b+" × "+d+") = "+r.raw[0]+"/"+r.raw[1],
   tr("Сократи дробь: ","Бөлшекті қысқарт: ","Reduce the fraction: ")+r.n+"/"+r.d
  ]:[
   tr("Деление на ненулевую дробь заменяем умножением на обратную.","Нөл емес бөлшекке бөлуді кері бөлшекке көбейтумен алмастырамыз.","Replace division by a nonzero fraction with multiplication by its reciprocal."),
   a+"/"+b+" × "+d+"/"+c+" = "+r.raw[0]+"/"+r.raw[1],
   tr("Сократи дробь: ","Бөлшекті қысқарт: ","Reduce the fraction: ")+r.n+"/"+r.d];
  if(stage>=1&&(op==="add"||op==="subtract")){bar(r.left,r.common,r.left+"/"+r.common);bar(r.right,r.common,r.right+"/"+r.common);}
  if(stage>=1&&op==="multiply"){const grid=document.createElementNS("http://www.w3.org/2000/svg","svg");grid.setAttribute("viewBox","0 0 180 120");grid.setAttribute("role","img");grid.setAttribute("aria-label",tr("Пересечение долей","Үлестер қиылысы","Overlap of fractions"));grid.style.width="100%";grid.style.maxHeight="120px";for(let y=0;y<d;y++)for(let x=0;x<b;x++){const rect=document.createElementNS(grid.namespaceURI,"rect");for(const [k,v] of Object.entries({x:x*180/b,y:y*120/d,width:180/b,height:120/d,fill:x<a&&y<c?"#5489bd":x<a||y<c?"#5489bd44":"none",stroke:"currentColor","stroke-width":.5}))rect.setAttribute(k,String(v));grid.append(rect);}visual.append(grid);}
  const ol=el("ol",undefined,out);steps.slice(0,stage).forEach(s=>el("li",s,ol));next.disabled=stage>=steps.length;
 }
 next.onclick=()=>{stage=Math.min(3,stage+1);draw();};for(const n of [select,...nums])n.addEventListener("input",()=>{stage=0;draw();});draw();
}
const fractions=el('section',undefined,root);fractions.id='fractionLab';fractions.className='lab-panel panel';mountFractionLab(fractions,lang,fractionModel);

function mountEquationLab(parent,lang,model){
 const tr=(ru,kk,en)=>lang==="kk"?kk:lang==="en"?en:ru;
 const el=(tag,text,host=parent)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;host.append(n);return n;};
 parent.replaceChildren();el("h2",tr("Уравнения: равенство двух частей","Теңдеу: екі жақтың теңдігі","Equations: balance both sides"));
 el("p",tr("Изменяй коэффициенты ax+b=cx+d. Одинаковое действие над обеими частями сохраняет равенство.","ax+b=cx+d коэффициенттерін өзгерт. Екі жаққа бірдей амал қолдану теңдікті сақтайды.","Change ax+b=cx+d coefficients. The same operation on both sides preserves equality."));
 const controls=el("div"),inputs=[3,7,0,25].map((v,i)=>{const label=el("label",["a","b","c","d"][i]+" ",controls),n=el("input",undefined,label);n.type="number";n.min=-24;n.max=24;n.step=1;n.value=i===3?22:v;n.style.width="4.5em";return n;});
 const equationView=el("div"),out=el("div");out.setAttribute("aria-live","polite");
 const next=el("button",tr("Следующий шаг","Келесі қадам","Next step"));next.type="button";
 const reset=el("button",tr("Сначала","Басынан","Restart"));reset.type="button";let stage=0;
 const expr=(a,b)=>a+"x "+(b<0?"− "+Math.abs(b):"+ "+b);
 function draw(){
  out.replaceChildren();equationView.replaceChildren();const [a,b,c,d]=inputs.map(n=>n.value.trim()===""?NaN:Number(n.value));let r;
  try{r=model(a,b,c,d);}catch(e){el("p",tr("Введи целые коэффициенты от −24 до 24.","−24 пен 24 аралығындағы бүтін коэффициенттерді енгіз.","Enter integer coefficients from −24 to 24."),out);next.disabled=true;return;}
  const original=expr(a,b)+" = "+expr(c,d);el("p",original,equationView);
  const reduced=String(r.coefficient)+"x = "+r.constant;
  const balance=el("div",undefined,equationView);balance.style.display="flex";balance.style.alignItems="center";balance.style.gap="8px";balance.style.justifyContent="center";
  const tile=(s)=>{const t=el("span",s,balance);t.style.border="1px solid currentColor";t.style.borderRadius="8px";t.style.padding="8px";t.style.flex="1";t.style.textAlign="center";};
  if(stage===0){tile(expr(a,b));el("strong","=",balance);tile(expr(c,d));}
  else if(stage===1){tile(expr(r.coefficient,b));el("strong","=",balance);tile(String(d));}
  else{tile(r.coefficient+"x");el("strong","=",balance);tile(String(r.constant));}
  const steps=[
   tr("Вычитаем "+c+"x из обеих частей, чтобы собрать переменные слева: ","Екі жақтан "+c+"x азайтып, айнымалыларды сол жаққа жинаймыз: ","Subtract "+c+"x from both sides to collect variables on the left: ")+expr(r.coefficient,b)+" = "+d,
   tr("Вычитаем "+b+" из обеих частей, чтобы убрать постоянное слагаемое: ","Тұрақты қосылғышты жою үшін екі жақтан "+b+" азайтамыз: ","Subtract "+b+" from both sides to remove the constant: ")+reduced
  ];
  if(r.kind==="one"){
   const x=r.den===1?String(r.n):r.n+"/"+r.den;
   steps.push(tr("Делим обе части на ненулевой коэффициент "+r.coefficient+": ","Екі жақты нөл емес "+r.coefficient+" коэффициентіне бөлеміз: ","Divide both sides by the nonzero coefficient "+r.coefficient+": ")+"x = "+x);
   const v=r.den===1?String(r.left):r.left+"/"+r.den;
   steps.push(tr("Подстановка в исходное уравнение: ","Бастапқы теңдеуге қою: ","Substitute in the original equation: ")+a+"×("+x+") + ("+b+") = "+c+"×("+x+") + ("+d+"); "+v+" = "+v);
  }else steps.push(r.kind==="all"?tr("0 = 0 верно при любом x: бесконечно много решений.","0 = 0 кез келген x үшін дұрыс: шексіз көп шешім.","0 = 0 holds for every x: infinitely many solutions."):tr("0 = "+r.constant+" — противоречие. Решений нет; делить на ноль нельзя.","0 = "+r.constant+" — қайшылық. Шешім жоқ; нөлге бөлуге болмайды.","0 = "+r.constant+" is a contradiction. No solution; division by zero is invalid."));
  const ol=el("ol",undefined,out);steps.slice(0,stage).forEach(s=>el("li",s,ol));next.disabled=stage>=steps.length;
 }
 next.onclick=()=>{stage++;draw();};reset.onclick=()=>{stage=0;draw();};inputs.forEach(n=>n.addEventListener("input",()=>{stage=0;draw();}));draw();
}
const guidedAlgebra=el('section',undefined,root);guidedAlgebra.id='equationLab';guidedAlgebra.className='lab-panel panel';mountEquationLab(guidedAlgebra,lang,guidedEquation);

// Contextual learning link: only known lab IDs, never arbitrary selectors.
const requestedLab=new URLSearchParams(location.search).get("focus");
if(["fractionLab","equationLab","quadraticLab","triangleLab","bubbleSortLab","binarySearchLab"].includes(requestedLab)){
 const target=document.getElementById(requestedLab);
 if(target){target.tabIndex=-1;target.focus({preventScroll:true});target.scrollIntoView({block:"start"});}
}
