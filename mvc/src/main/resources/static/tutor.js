"use strict";
(() => {
 const button=document.getElementById("hintNext");if(!button)return;
 const output=document.getElementById("hintText"),lang=document.documentElement.lang;
 let depth=Math.max(0,Number(button.dataset.depth)||0),shown=0;
 const errors={ru:"Не удалось загрузить подсказку. Обнови страницу и попробуй снова.",kk:"Көмекті жүктеу мүмкін болмады. Бетті жаңарт.",en:"Hint unavailable. Reload and try again."};
 button.addEventListener("click",async()=>{
  const requested=shown===0?Math.max(1,depth):Math.min(3,shown+1);
  button.disabled=true;
  try{
   const response=await fetch(button.dataset.url,{method:"POST",headers:{"Content-Type":"application/x-www-form-urlencoded"},body:new URLSearchParams({depth:String(requested),csrf:button.dataset.csrf}),credentials:"same-origin"});
   if(!response.ok)throw Error("hint");
   const data=await response.json();shown=data.depth;depth=Math.max(depth,shown);output.textContent="H"+shown+" · "+data.text;
  }catch(e){output.textContent=errors[lang]||errors.en;}
  finally{button.disabled=shown===3;}
 });
})();
