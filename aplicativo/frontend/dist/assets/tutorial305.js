import {lessons} from './tutorial305-data.js';
import {renderLab} from './tutorial305-lab.js';
const $=id=>document.getElementById(id);
const key='sintomar.tutorial.v305';
const total=lessons.reduce((n,l)=>n+l.steps.length,0);
const ids=new Set(lessons.flatMap(l=>l.steps.map((_,i)=>`${l.id}:${i}`)));
let stored={};try{stored=JSON.parse(localStorage.getItem(key)||'{}')||{}}catch{}
let done=new Set(Array.isArray(stored.done)?stored.done.filter(x=>ids.has(x)):[]);
let li=Number.isInteger(stored.lesson)&&stored.lesson>=0&&stored.lesson<lessons.length?stored.lesson:0;
let si=Number.isInteger(stored.step)&&stored.step>=0&&stored.step<lessons[li].steps.length?stored.step:0;
let checked=false;
function save(){try{localStorage.setItem(key,JSON.stringify({done:[...done],lesson:li,step:si}))}catch{}}
const current=()=>lessons[li].steps[si];const currentId=()=>`${lessons[li].id}:${si}`;
const node=(tag,attrs={},text='')=>{const e=document.createElement(tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);if(text)e.textContent=text;return e};
function normalize(value){return String(value).normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim().toLowerCase()}
function renderNav(){
  const nav=$('t305-lessons'),oldScroll=nav.scrollTop;
  nav.replaceChildren(...lessons.map((l,i)=>{const count=l.steps.filter((_,j)=>done.has(`${l.id}:${j}`)).length;const btn=node('button',{type:'button',class:'t305-lesson','aria-label':`${l.title}, ${count} de ${l.steps.length} concluídos`});if(i===li)btn.setAttribute('aria-current','step');btn.append(node('span',{},count===l.steps.length?'✓':String(i+1).padStart(2,'0')),node('span',{},l.title.replace(/^\d+ · /,'')+` (${count}/${l.steps.length})`));btn.addEventListener('click',()=>{li=i;si=l.steps.findIndex((_,j)=>!done.has(`${l.id}:${j}`));if(si<0)si=0;render(true)});return btn}));
  nav.scrollTop=oldScroll;if(nav.scrollHeight>nav.clientHeight){const active=nav.querySelector('[aria-current=step]');const nr=nav.getBoundingClientRect(),ar=active.getBoundingClientRect();if(ar.top<nr.top)nav.scrollTop+=ar.top-nr.top;else if(ar.bottom>nr.bottom)nav.scrollTop+=ar.bottom-nr.bottom}
  $('t305-summary').textContent=`${done.size} de ${total} exercícios concluídos`;const progress=$('t305-progress');progress.max=total;progress.value=done.size;$('t305-complete').hidden=done.size!==total;
}
function setFeedback(kind,message){const n=$('t305-feedback');n.hidden=false;n.dataset.kind=kind;n.textContent=message}
function render(focus=false){
  const lesson=lessons[li],s=current();checked=done.has(currentId());renderNav();
  const intro=$('t305-intro'),route=new URL(lesson.route,location.origin);route.searchParams.set('tutorial','1');intro.replaceChildren(node('h2',{},lesson.title),node('p',{},lesson.description),node('a',{href:route.pathname+route.search,target:'_blank',rel:'noopener noreferrer'},'Visita guiada à tela real ↗ (opcional; não execute ações com dados reais)'));
  $('t305-step-label').textContent=`EXERCÍCIO ${si+1} DE ${lesson.steps.length}`;$('t305-exercise-title').textContent=s.title;$('t305-explanation').textContent=s.why;$('t305-task').textContent=s.task;$('t305-check').textContent=s.action;
  const fields=$('t305-fields');fields.replaceChildren();
  s.fields.forEach((f,i)=>{const id=`t305-input-${i}`,wrap=node('div',{class:'t305-field'});let input;
    if(f.type==='check'){input=node('input',{id,type:'checkbox'});const label=node('label',{for:id,class:'t305-checklabel'});label.append(input,node('span',{},f.label));wrap.append(label)}
    else {wrap.append(node('label',{for:id},f.label));if(f.type==='select'){input=node('select',{id});input.append(node('option',{value:''},'Selecione uma opção…'));for(const option of f.options)input.append(node('option',{value:option},option))}else{input=node('input',{id,type:'text',autocomplete:'off',maxlength:'80',placeholder:f.hint||'Somente o exemplo fictício'});if(f.hint)wrap.append(node('small',{},`Exemplo de treino: ${f.hint}`))}wrap.append(input)}
    fields.append(wrap);
  });
  $('t305-feedback').hidden=true;if(checked)setFeedback('success','Exercício já concluído. Você pode refazer ou avançar.');
  $('t305-prev').disabled=li===0&&si===0;$('t305-next').disabled=!checked;
  $('t305-next').textContent=li===lessons.length-1&&si===lesson.steps.length-1?'Finalizar trilha':'Próximo exercício →';save();if(focus)$('t305-exercise-title').focus();
  renderLab(lesson.id,$('t305-lab'));
}
$('t305-form').addEventListener('submit',e=>{e.preventDefault();const s=current(),wrong=[];s.fields.forEach((f,i)=>{const input=$(`t305-input-${i}`);const valid=f.type==='check'?input.checked===f.expected:normalize(input.value)===normalize(f.expected);if(!valid)wrong.push(i)});
  if(wrong.length){setFeedback('error','Ainda não. Confira '+wrong.map(i=>s.fields[i].label).join(', ')+' e tente novamente. A opção Mostrar dica explica o que observar.');$(`t305-input-${wrong[0]}`).focus();return}
  done.add(currentId());checked=true;save();renderNav();setFeedback('success','✓ Correto! '+s.result);$('t305-next').disabled=false;
});
$('t305-hint').addEventListener('click',()=>{const s=current();setFeedback('hint','Dica: '+(s.hint||s.why)+' Procure a opção que corresponde à tarefa e use apenas o exemplo indicado.')});
$('t305-next').addEventListener('click',()=>{if(!checked)return;if(si+1<lessons[li].steps.length)si++;else if(li+1<lessons.length){li++;si=0}else{renderNav();if(done.size===total){$('t305-complete').hidden=false;$('t305-complete').scrollIntoView({behavior:'smooth',block:'start'});return}const next=lessons.findIndex(l=>l.steps.some((_,i)=>!done.has(`${l.id}:${i}`)));li=next;si=lessons[li].steps.findIndex((_,i)=>!done.has(`${lessons[li].id}:${i}`))}render(true)});
$('t305-prev').addEventListener('click',()=>{if(si>0)si--;else if(li>0){li--;si=lessons[li].steps.length-1}render(true)});
$('t305-reset').addEventListener('click',()=>{if(!window.confirm('Reiniciar apenas o progresso do tutorial? Nenhum registro do sistema será alterado.'))return;done.clear();li=0;si=0;render(true)});
let theme='light';try{theme=localStorage.getItem('sintomar.theme')||'light';const size=localStorage.getItem('sintomar.textSize');if(['normal','large','extra'].includes(size))document.documentElement.dataset.textSize=size;document.documentElement.dataset.highContrast=String(localStorage.getItem('sintomar.highContrast')==='true')}catch{}if(!['light','dark','clinic'].includes(theme))theme='light';document.documentElement.dataset.theme=theme;$('theme-toggle').value=theme;$('theme-toggle').addEventListener('change',()=>{document.documentElement.dataset.theme=$('theme-toggle').value;try{localStorage.setItem('sintomar.theme',$('theme-toggle').value)}catch{}});
render();
