// IRRF mês a mês, com e sem a GRAM na base. Tabelas oficiais de 2022 a 2026 (redução da Lei 15.270/2025 em 2026).
const T=[[202201,0,[[1903.98,0,0],[2826.65,.075,142.8],[3751.05,.15,354.8],[4664.68,.225,636.13],[1/0,.275,869.36]]],
[202305,528,[[2112,0,0],[2826.65,.075,158.4],[3751.05,.15,370.4],[4664.68,.225,651.73],[1/0,.275,884.96]]],
[202402,564.8,[[2259.2,0,0],[2826.65,.075,169.44],[3751.05,.15,381.44],[4664.68,.225,662.77],[1/0,.275,896]]],
[202505,607.2,[[2428.8,0,0],[2826.65,.075,182.16],[3751.05,.15,394.16],[4664.68,.225,675.49],[1/0,.275,908.73]]]];
function irrf(bruto,contrib,ym){const t=T.filter(x=>x[0]<=ym).pop(),base=Math.max(0,bruto-Math.max(contrib,t[1])),f=t[2].find(x=>base<=x[0]);
let i=Math.max(0,base*f[1]-f[2]);if(ym>=202601){const r=bruto<=5000?312.89:bruto<=7350?978.62-.133145*bruto:0;i=Math.max(0,i-r)}return i}
function estimar(bruto,gram,desde,hoje){const c=bruto*.105;let total=0,meses=0;const y=hoje.getFullYear(),m=hoje.getMonth()+1;
for(let k=1;k<=60;k++){const d=new Date(y,m-1-k,1),ym=d.getFullYear()*100+d.getMonth()+1;if(ym<Math.max(202201,desde))break;total+=irrf(bruto,c,ym)-irrf(bruto-gram,c,ym);meses++}
return{mes:irrf(bruto,c,y*100+m)-irrf(bruto-gram,c,y*100+m),total,meses}}
