// Pure bounded models, no eval or execution of learner-supplied code.
export function equation(a,b,c){return a===0?(b===c?{kind:"all"}:{kind:"none"}):{kind:"one",x:(c-b)/a};}
export function quadratic(a,b,c){return {d:b*b-4*a*c,vertex:a===0?null:{x:-b/(2*a),y:c-b*b/(4*a)}};}
export function triangle(h,degrees){const angle=degrees*Math.PI/180;return {opposite:h*Math.sin(angle),adjacent:h*Math.cos(angle),area:h*h*Math.sin(angle)*Math.cos(angle)/2};}
export function diceProbability(target){let count=0;for(let a=1;a<=6;a++)for(let b=1;b<=6;b++)if(a+b===target)count++;return {count,total:36};}
export function stats(values){const sorted=[...values].sort((a,b)=>a-b),n=sorted.length;return {mean:sorted.reduce((a,b)=>a+b,0)/n,median:(sorted[Math.floor((n-1)/2)]+sorted[Math.floor(n/2)])/2,range:sorted[n-1]-sorted[0]};}
export function bubbleFrames(values){
 const a=[...values],frames=[{values:[...a],pair:[],kind:"start"}];
 for(let end=a.length-1;end>0;end--)for(let j=0;j<end;j++){
  const swap=a[j]>a[j+1];
  frames.push({values:[...a],pair:[j,j+1],kind:"compare"});
  if(swap)[a[j],a[j+1]]=[a[j+1],a[j]];
  frames.push({values:[...a],pair:[j,j+1],kind:swap?"swap":"keep"});
 }
 frames.push({values:[...a],pair:[],kind:"done"});return frames;
}
export function binaryFrames(values,target){
 let lo=0,hi=values.length-1;const out=[];
 while(lo<=hi){const mid=Math.floor((lo+hi)/2),v=values[mid];out.push({lo,hi,mid,kind:v===target?"found":v<target?"right":"left"});if(v===target)return out;if(v<target)lo=mid+1;else hi=mid-1;}
 out.push({lo,hi,mid:-1,kind:"missing"});return out;
}
export function structureStep(values,kind,operation,value){
 if(!["stack","queue"].includes(kind)||!["add","remove"].includes(operation))throw Error("invalid operation");
 const next=[...values];if(operation==="add"){if(next.length>=8||!Number.isInteger(value)||value<0||value>99)return {values:next,kind:"invalid"};next.push(value);return {values:next,kind:"added"};}
 if(!next.length)return {values:next,kind:"empty"};
 return {values:next,kind:"removed",value:kind==="stack"?next.pop():next.shift()};
}

export function fractionModel(a,b,c,d,op){
 if(![a,b,c,d].every(Number.isInteger)||b<1||d<1||b>12||d>12||a<0||c<0||a>b||c>d||!["add","subtract","multiply","divide"].includes(op))throw Error("Invalid fraction");
 const gcd=(x,y)=>y?gcd(y,x%y):Math.abs(x);
 if(op==="divide"&&c===0)return {kind:"undefined"};
 const common=b*d/gcd(b,d),left=a*(common/b),right=c*(common/d);
 const raw=op==="add"?[left+right,common]:op==="subtract"?[left-right,common]:op==="multiply"?[a*c,b*d]:[a*d,b*c];
 const g=gcd(raw[0],raw[1]);return {kind:"number",common,left,right,raw,n:raw[0]/g,d:raw[1]/g};
}

export function guidedEquation(a,b,c,d){
 if(![a,b,c,d].every(v=>Number.isInteger(v)&&Math.abs(v)<=24))throw Error("Invalid coefficients");
 const coefficient=a-c,constant=d-b;
 if(coefficient===0)return {kind:constant===0?"all":"none",coefficient,constant};
 const gcd=(x,y)=>y?gcd(y,x%y):Math.abs(x),g=gcd(constant,coefficient),sign=Math.sign(coefficient);
 const n=sign*constant/g||0,den=Math.abs(coefficient)/g;
 return {kind:"one",coefficient,constant,n,den,left:a*n+b*den,right:c*n+d*den};
}

export function regression(points,slope,intercept){
 if(!Array.isArray(points)||points.length<2||points.length>100||!points.every(p=>Array.isArray(p)&&p.length===2&&p.every(v=>Number.isFinite(v)&&Math.abs(v)<=1000))||![slope,intercept].every(v=>Number.isFinite(v)&&Math.abs(v)<=1000000))throw Error("Invalid regression input");
 const n=points.length,mx=points.reduce((s,p)=>s+p[0],0)/n,my=points.reduce((s,p)=>s+p[1],0)/n;
 const sxx=points.reduce((s,p)=>s+(p[0]-mx)**2,0),sxy=points.reduce((s,p)=>s+(p[0]-mx)*(p[1]-my),0);
 const residuals=points.map(([x,y])=>y-(slope*x+intercept)),sse=residuals.reduce((s,e)=>s+e*e,0);
 const best=sxx===0?null:{slope:sxy/sxx,intercept:my-(sxy/sxx)*mx};
 return {residuals,sse,rmse:Math.sqrt(sse/n),best};
}
