"use strict";
(() => {
 const form=document.getElementById("mainAnswerForm"),result=document.getElementById("result"),owner=form||result;
 if(!owner||!owner.dataset.scope||!owner.dataset.question)return;
 const key="academy-draft/v1/"+owner.dataset.scope+"/"+owner.dataset.question;
 try{
  if(result){sessionStorage.removeItem(key);return;}
  const fields=[...form.querySelectorAll('input[name="answer"]')];
  const saved=sessionStorage.getItem(key);
  if(saved!==null){for(const field of fields){if(field.type==="radio")field.checked=field.value===saved;else field.value=saved;}}
  const save=()=>{try{const field=fields.find(f=>f.type!=="radio"||f.checked);if(field&&field.value)sessionStorage.setItem(key,field.value.slice(0,2000));else sessionStorage.removeItem(key);}catch(e){}};
  form.addEventListener("input",save);form.addEventListener("change",save);
 }catch(e){}
})();
