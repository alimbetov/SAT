"use strict";
(() => {
  const steps=[...document.querySelectorAll("#extraSteps > li")],controls=document.getElementById("lessonControls");
  if(!controls||steps.length<2)return;
  const prev=document.getElementById("lessonPrev"),next=document.getElementById("lessonNext"),all=document.getElementById("lessonAll"),status=document.getElementById("lessonStepStatus");
  const strings={ru:["Шаг","Все шаги","По одному шагу"],kk:["Қадам","Барлық қадамдар","Бір қадамнан"],en:["Step","All steps","One step at a time"]}[document.documentElement.lang]||["Step","All steps","One step at a time"];
  let index=0,expanded=false;
  function render(){
    steps.forEach((step,i)=>{step.hidden=!expanded&&i>index;});
    prev.disabled=expanded||index===0;next.disabled=expanded||index===steps.length-1;
    all.textContent=expanded?strings[2]:strings[1];all.setAttribute("aria-pressed",String(expanded));
    status.textContent=expanded?strings[1]:strings[0]+" "+(index+1)+" / "+steps.length;
  }
  prev.addEventListener("click",()=>{if(index>0)index--;render();});
  next.addEventListener("click",()=>{if(index<steps.length-1)index++;render();});
  all.addEventListener("click",()=>{expanded=!expanded;render();});
  controls.hidden=false;render();
})();
