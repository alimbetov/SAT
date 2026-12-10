"use strict";
/* DESIGN-R2.1: progressive worked solution (shared). */
function academyStepPlayer(steps,controls,lang){
 if(!controls||steps.length<2)return;
 const prev=controls.querySelector("[data-ka-prev]"),next=controls.querySelector("[data-ka-next]"),all=controls.querySelector("[data-ka-all]"),status=controls.querySelector("[data-ka-status]");
 if(!prev||!next||!all||!status)return;
 const strings={ru:["Шаг","Все шаги","По одному шагу"],kk:["Қадам","Барлық қадамдар","Бір қадамнан"],en:["Step","All steps","One step at a time"]}[lang]||["Step","All steps","One step at a time"];
 let index=0,expanded=false;
 function draw(){
  steps.forEach((step,i)=>{step.hidden=!expanded&&i>index;});
  prev.disabled=expanded||index===0;next.disabled=expanded||index===steps.length-1;
  all.textContent=expanded?strings[2]:strings[1];all.setAttribute("aria-pressed",String(expanded));
  status.textContent=expanded?strings[1]:strings[0]+" "+(index+1)+" / "+steps.length;
 }
 prev.addEventListener("click",()=>{if(index>0)index--;draw();});
 next.addEventListener("click",()=>{if(index<steps.length-1)index++;draw();});
 all.addEventListener("click",()=>{expanded=!expanded;draw();});
 controls.hidden=false;draw();
}
/* END DESIGN STEP PLAYER */
(() => {
 const controls=document.getElementById("lessonControls");
 if(!controls)return;
 for(const [id,attr] of [["lessonPrev","prev"],["lessonNext","next"],["lessonAll","all"],["lessonStepStatus","status"]]){const el=document.getElementById(id);if(el)el.setAttribute("data-ka-"+attr,"");}
 academyStepPlayer([...document.querySelectorAll("#extraSteps > li")],controls,document.documentElement.lang);
})();
