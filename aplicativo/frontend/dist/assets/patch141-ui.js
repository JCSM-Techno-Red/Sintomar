import {inicial} from "./rotulos201.js";
import {createShift} from "./gestao20.js";
// Sintomar 14.1 — components for the existing React workspace. No new external dependencies.
export function createPatch141(React, api, download) {
  const h = React.createElement, {useState, useEffect, useMemo} = React;
  const Shift=createShift(React,api,download);
  const emptyMeasures = () => ({peso_kg:'', altura_cm:'',temperatura_c:'',glicose:'',contexto:'Desconhecido',tipo:'Não informado',horario:'',observacoes:''});
  const emptyFilters = () => ({inicio:'', fim:'', mapa:''});
  const number = v => v === '' || v == null ? null : Number(v);
  const format = v => v == null ? 'Não informado' : new Intl.NumberFormat('pt-BR', {maximumFractionDigits:2}).format(v);
  const norm = text => String(text).normalize('NFD').replace(/\p{M}/gu,'').toLowerCase().trim();
  const valid = m => [[m.peso_kg,.1,1000],[m.altura_cm,1,300]].every(([v,min,max])=>number(v)===null || (Number.isFinite(number(v))&&number(v)>=min&&number(v)<=max));
  const bmi = m => valid(m) && number(m.peso_kg) !== null && number(m.altura_cm) !== null ? number(m.peso_kg)/(number(m.altura_cm)/100)**2 : null;
  function measurePayload(m) { return {peso_kg:number(m.peso_kg),altura_cm:number(m.altura_cm),temperatura_c:number(m.temperatura_c),glicemia:m.glicose?{valor:Number(m.glicose),contexto:m.contexto,tipo:m.tipo,horario:localISO(m.horario),observacoes:m.observacoes}:null}; }
  function AntroFields({value,onChange,disabled}) {
    const field = (key,label,unit,min,max) => h('label',null,h('span',null,label+' ('+unit+')'),h('input',{type:'number',inputMode:'decimal',min,max,step:'any',value:value[key],disabled,onChange:e=>onChange({...value,[key]:e.target.value}),placeholder:'Opcional'}));
    const update=(key,v)=>onChange({...value,[key]:v,...(key==="glicose" && !value.horario ? {horario:localInput(new Date())}:{})});
    const select=(key,title,options)=>h("label",null,title,h("select",{"aria-label":title,value:value[key],disabled,onChange:e=>update(key,e.target.value)},options.map(option=>h("option",{key:option},option))));
    return h('section',{className:'card p141-antro'},h('div',{className:'p141-title'},h('h2',null,'Medidas da avaliação'),h('small',null,'Opcionais · nesta avaliação')),
      h('div',{className:'p141-measures'},field('peso_kg','Peso','kg',.1,1000),field('altura_cm','Altura','cm',1,300),h('div',{className:'p141-imc'},h('span',null,'IMC (kg/m²)'),h('output',{'aria-live':'polite'},bmi(value)===null?'—':format(bmi(value))))),
      h('div',{className:'p141-measures'},field('temperatura_c','Temperatura corporal atual','°C',0.1,59.9),h("label",null,"Glicemia (mg/dL)",h("input",{type:"number",step:"any",disabled,value:value.glicose,placeholder:"Opcional",onChange:e=>update("glicose",e.target.value)}))),
      value.glicose&&h("div",{className:"p141-measures"},select("contexto","Contexto",["Desconhecido","Jejum","Pós-prandial","Casual"]),select("tipo","Tipo de medição",["Não informado","Capilar","Laboratorial"]),h("label",null,"Horário da medição",h("input",{type:"datetime-local",disabled,value:value.horario,onChange:e=>update("horario",e.target.value)})),h("label",null,"Observações da glicemia",h("input",{maxLength:500,disabled,value:value.observacoes,onChange:e=>update("observacoes",e.target.value)}))),
      !valid(value)&&h('p',{role:'alert',className:'dash-erro'},'Informe peso entre 0,1 e 1000 kg e altura entre 1 e 300 cm.'),
      h('p',{className:'p141-note'},disabled?'Selecione um paciente para registrar medidas.':'O IMC é calculado automaticamente e não altera o motor de compatibilidade.'));
  }
  function AntroView({value,temperatura,glicemia,idade}) {
    return h('section',{className:'card p141-antro p141-antro-read'},h('h2',null,'Medidas da avaliação'),idade&&h('p',null,'Idade no atendimento: '+idade),glicemia&&h('p',null,'Glicemia: '+format(glicemia.valor)+' mg/dL · '+glicemia.contexto+' · '+glicemia.tipo+' · '+new Date(glicemia.horario).toLocaleString('pt-BR')+(glicemia.observacoes?' · '+glicemia.observacoes:'')),temperatura!=null&&h('p',null,'Temperatura corporal: '+format(temperatura)+' °C'),value?h('dl',{className:'p141-measures'},...[["Peso", "peso_kg", " kg"],["Altura", "altura_cm", " cm"],["IMC", "imc", " kg/m²"]].map(([label,key,unit])=>h('div',{key},h('dt',null,label),h('dd',null,format(value[key])+(value[key]!=null?unit:''))))):h('p',{className:'p141-note'},'Sem medidas antropométricas nesta avaliação.'));
  }
  const day = (value,next=false) => {const [y,m,d]=value.split('-').map(Number);return new Date(y,m-1,d+(next?1:0)).toISOString();};
  function historyQuery(f) {return {limite:500,...(f.inicio?{inicio:day(f.inicio)}:{}),...(f.fim?{fim:day(f.fim,true)}:{}),...(f.mapa!==''?{mapa:f.mapa==='sim'}:{})};}
  function HistoryFilters({value,onChange}) {
    const field=(key,label)=>h('label',null,h('span',null,label),h('input',{type:'date',value:value[key],onChange:e=>onChange({...value,[key]:e.target.value})}));
    const period=days=>{const end=new Date(),start=new Date();start.setDate(start.getDate()-days+1);onChange({...value,inicio:localInput(start).slice(0,10),fim:localInput(end).slice(0,10)})};
    return h('section',{className:'card p141-filters','aria-label':'Filtros do histórico'},field('inicio','Data inicial'),field('fim','Data final'),h('label',null,h('span',null,'Mapa corporal'),h('select',{value:value.mapa,onChange:e=>onChange({...value,mapa:e.target.value})},h('option',{value:''},'Todos'),h('option',{value:'sim'},'Com marcação'),h('option',{value:'nao'},'Sem marcação'))),h('button',{type:'button',className:'btn btn-secondary',onClick:()=>onChange(emptyFilters())},'Limpar filtros'),h('div',{className:'p141-quick'},h('span',null,'Período rápido:'),h('button',{type:'button',className:'btn btn-ghost',onClick:()=>period(1)},'Hoje'),h('button',{type:'button',className:'btn btn-ghost',onClick:()=>period(7)},'Últimos 7 dias')));
  }
  function MedIndex(){
    const [data,setData]=useState(null),[err,setErr]=useState(''),[query,setQuery]=useState(''),[source,setSource]=useState(''),[chosen,setChosen]=useState(''),[retry,setRetry]=useState(0);
    useEffect(()=>{const c=new AbortController();setErr('');api.get('/biblioteca/acervo',{signal:c.signal}).then(({data})=>{if(!c.signal.aborted)setData(data)}).catch(()=>{if(!c.signal.aborted)setErr('Não foi possível carregar as referências.')});return()=>c.abort()},[retry]);
    const rows=useMemo(()=>{const map=new Map();for(const [sintoma,refs] of Object.entries(data?.sintomas||{}))for(const ref of refs){const k=norm(ref.nome);if(!map.has(k))map.set(k,{nome:ref.nome,refs:[]});map.get(k).refs.push({...ref,sintoma})}return [...map.values()].sort((a,b)=>a.nome.localeCompare(b.nome,'pt-BR'));},[data]);
    const host = url=>{try{return new URL(url).hostname}catch{return ''}};
    const sources=[...new Set(rows.flatMap(r=>r.refs.map(x=>host(x.fonte))))].filter(Boolean).sort();
    const terms=norm(query).split(/\s+/).filter(Boolean);
    const filtered=rows.map(r=>({...r,refs:r.refs.filter(x=>!source||host(x.fonte)===source)})).filter(r=>r.refs.length&&terms.every(t=>norm([r.nome,...r.refs.map(x=>x.sintoma)].join(' ')).includes(t)));
    const active=filtered.find(x=>x.nome===chosen)||filtered[0];
    if(err)return h('div',{role:'alert'},err,' ',h('button',{className:'btn btn-secondary',onClick:()=>setRetry(x=>x+1)},'Tentar novamente'));
    if(!data)return h('p',{role:'status'},'Carregando referências…');
    return h(React.Fragment,null,h('p',{className:'p141-note'},'Índice documental de princípios ativos presentes no acervo local. Os sintomas vinculados são referências cadastradas, não indicações confirmadas, prescrição ou avaliação de segurança individual.'),
      h('div',{className:'bib-filtros'},h('label',null,'Buscar princípio ativo ou sintoma',h('input',{type:'search',value:query,onChange:e=>setQuery(e.target.value),placeholder:'Digite para pesquisar'})),h('label',null,'Fonte',h('select',{value:source,onChange:e=>setSource(e.target.value)},h('option',{value:''},'Todas as fontes'),...sources.map(x=>h('option',{key:x,value:x},x))))),
      h('p',{role:'status',className:'bib-contagem'},`${filtered.length} de ${rows.length} princípios ativos · acervo local`),
      active?h('div',{className:'bib-paineis'},h('nav',{'aria-label':'Princípios ativos encontrados'},...filtered.map(x=>h('button',{key:x.nome,'aria-current':active.nome===x.nome?'true':undefined,onClick:()=>setChosen(x.nome)},inicial(x.nome)))),h('article',null,h('h2',null,inicial(active.nome)),h('p',{className:'p141-note'},'Referências associadas a sintomas no catálogo; consulte as fontes originais.'),...active.refs.map((r,i)=>h('section',{key:i,className:'p141-reference'},h('h3',null,inicial(r.sintoma)),h('a',{href:r.fonte,target:'_blank',rel:'noreferrer'},'Consultar fonte · '+host(r.fonte)))))):h('p',null,'Nenhum princípio ativo encontrado.'));
  }
  const localInput=d=>{const p=n=>String(n).padStart(2,'0');return `${d.getFullYear()}-${p(d.getMonth()+1)}-${p(d.getDate())}T${p(d.getHours())}:${p(d.getMinutes())}`;};
  const localISO=value=>{const date=new Date(value),offset=-date.getTimezoneOffset(),p=n=>String(n).padStart(2,'0');return `${localInput(date)}:00${offset<0?'-':'+'}${p(Math.floor(Math.abs(offset)/60))}:${p(Math.abs(offset)%60)}`;};
  function Turno(){
    const [inicio,setInicio]=useState(()=>{const d=new Date();d.setHours(0,0,0,0);return localInput(d)}),[fim,setFim]=useState(()=>localInput(new Date(Date.now()+60000))),[data,setData]=useState(null),[loading,setLoading]=useState(false),[error,setError]=useState('');
    const validPeriod=()=>inicio&&fim&&new Date(inicio)<new Date(fim)&&(new Date(fim)-new Date(inicio))<=31*86400000;
    const params=()=>({inicio:localISO(inicio),fim:localISO(fim)});
    async function run(formato){if(!validPeriod()){setError('Informe um período válido de até 31 dias.');return}setLoading(true);setError('');if(!formato)setData(null);try{const p=params();if(formato){await download('/turno/exportar?'+new URLSearchParams({...p,formato}),`sintomar-relatorio-turno.${formato}`)}else{const result=await api.get('/turno/resumo',{params:p});setData(result.data)}}catch{setError('Não foi possível gerar o relatório. Tente novamente.')}finally{setLoading(false)}}
    const change=(setter,e)=>{setter(e.target.value);setData(null);setError('')};
    return h('div',null,h('header',{className:'page-header'},h('div',null,h('p',{className:'page-eyebrow'},'Gestão'),h('h1',{className:'page-title'},'Relatório de turno'),h('p',{className:'page-subtitle'},'Relatório gerencial dos atendimentos registrados, sem nomes ou identificadores diretos.'))),h(Shift),h('section',{className:'card p141-turno'},h('div',{className:'p141-filters'},h('label',null,h('span',null,'Início do período (horário local)'),h('input',{type:'datetime-local',value:inicio,disabled:loading,onChange:e=>change(setInicio,e)})),h('label',null,h('span',null,'Fim do período (horário local)'),h('input',{type:'datetime-local',value:fim,disabled:loading,onChange:e=>change(setFim,e)})),h('button',{className:'btn btn-primary',disabled:loading,onClick:()=>run()},loading?'Processando…':'Gerar resumo')),
      h('div',{className:'p141-actions'},h('button',{className:'btn btn-secondary',disabled:loading,onClick:()=>run('pdf')},'Baixar PDF'),h('button',{className:'btn btn-secondary',disabled:loading,onClick:()=>run('csv')},'Baixar CSV')),h('p',{className:'p141-note'},'O fim do período é exclusivo. Somente avaliações salvas são contabilizadas; as notas de pendências ficam na gestão de turnos.')),error&&h('p',{role:'alert',className:'dash-erro'},error),data&&h(React.Fragment,null,h('div',{className:'stat-grid p141-summary'},...[["Avaliações",data.avaliacoes],["Pacientes distintos",data.pacientes_distintos],["Com mapa corporal",data.com_mapa],["Com antropometria",data.com_antropometria],["Sem hipótese principal",data.sem_hipotese]].map(([k,v])=>h('div',{className:'card p141-stat',key:k},h('span',null,k),h('strong',null,v)))),h('div',{className:'p141-tables'},...[["Sintomas mais registrados",data.sintomas],["Hipóteses principais (não confirmadas)",data.hipoteses]].map(([title,items])=>h('section',{className:'card p141-turno',key:title},h('h2',null,title),items.length?h('ul',{className:'p141-counts'},...items.map(x=>h('li',{key:x.nome},h('span',null,inicial(x.nome)),h('strong',null,x.total)))):h('p',null,'Nenhum registro no período.'))))));
  }
  return {emptyMeasures,emptyFilters,valid,measurePayload,AntroFields,AntroView,historyQuery,HistoryFilters,MedIndex,Turno};
}
