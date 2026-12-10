"use strict";
(() => {
 const button=document.getElementById("hintNext");if(!button)return;
 const output=document.getElementById("hintText"),lang=document.documentElement.lang;
 let depth=Math.max(0,Number(button.dataset.depth)||0),shown=0;
 const errors={ru:"Не удалось загрузить подсказку. Обнови страницу и попробуй снова.",kk:"Көмекті жүктеу мүмкін болмады. Бетті жаңарт.",en:"Hint unavailable. Reload and try again."};
 button.addEventListener("click",async()=>{
  const requested=shown===0?Math.min(3,Math.max(1,depth)):Math.min(3,shown+1);
  button.disabled=true;
  try{
   const response=await fetch(button.dataset.url,{method:"POST",headers:{"Content-Type":"application/x-www-form-urlencoded"},body:new URLSearchParams({depth:String(requested),csrf:button.dataset.csrf}),credentials:"same-origin"});
   if(!response.ok)throw Error("hint");
   const data=await response.json();shown=data.depth;depth=Math.max(depth,shown);output.textContent="H"+shown+" · "+data.text;
  }catch(e){output.textContent=errors[lang]||errors.en;}
  finally{button.disabled=shown===3;}
 });
 const guided=document.getElementById("guidedOpen"),panel=document.getElementById("guidedPanel");
 if(guided){
  const labels={ru:["Основная идея","Пошаговое решение","Проверка","Типичные ошибки","Другой способ","Разбор вариантов","Контрольное упражнение"],kk:["Негізгі идея","Қадамдық шешім","Тексеру","Жиі қателер","Басқа әдіс","Нұсқаларды талдау","Бақылау тапсырмасы"],en:["Core idea","Step-by-step solution","Verification","Common mistakes","Another method","Answer choices explained","Transfer exercise"]}[lang];
  guided.addEventListener("click",async()=>{
   if(!panel.hidden){panel.hidden=true;return;}
   const submits=[...document.querySelectorAll('form button[type="submit"]')].filter(b=>!b.disabled);
   submits.forEach(b=>b.disabled=true);guided.disabled=true;
   try{
    const response=await fetch(guided.dataset.url,{method:"POST",headers:{"Content-Type":"application/x-www-form-urlencoded"},body:new URLSearchParams({csrf:guided.dataset.csrf}),credentials:"same-origin"});
    if(!response.ok)throw Error("solution");
    const data=await response.json(),lesson=data.lesson;
    depth=Math.max(depth,data.depth);panel.replaceChildren();
    const append=(tag,text,parent=panel)=>{const el=document.createElement(tag);el.textContent=text;parent.append(el);return el;};
    const section=(title,value)=>{if(value){append("h3",title);append("p",value);}};
    append("h2","H4 · "+guided.textContent);
    section(labels[0],lesson.concept);append("h3",labels[1]);const ol=append("ol","");lesson.steps.forEach(s=>append("li",s,ol));
    section(labels[2],lesson.check);section(labels[3],lesson.trap);section(labels[4],lesson.alternative);
    if(lesson.options.length){append("h3",labels[5]);const ul=append("ul","");lesson.options.forEach(o=>append("li",o.choice+" — "+o.explanation,ul));}
    section(labels[6],lesson.transferPrompt);panel.hidden=false;
   }catch(e){panel.textContent=errors[lang]||errors.en;panel.hidden=false;}
   finally{guided.disabled=false;submits.forEach(b=>b.disabled=false);}
  });
 }
})();
