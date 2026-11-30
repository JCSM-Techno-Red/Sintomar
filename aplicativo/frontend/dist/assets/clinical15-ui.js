import {inicial} from "./rotulos201.js";
// Sintomar 15 — structured clinical notes. These fields are documentary, not rules of inference.
export function createClinical15(React, api) {
  const h = React.createElement, {useEffect,useState} = React;
  const empty = () => ({details:{},context:{}});
  const hasValue = v => v !== '' && v != null;
  const clean = v => typeof v === 'string' ? v.trim() : v;
  const own = (obj,key) => Object.hasOwn(obj,key) ? obj[key] : undefined;
  const symptomFields = [
    ['intensidade','Intensidade (0–10)','number'],
    ['inicio','Início',['Súbito','Gradual','Desconhecido']],
    ['duracao','Duração','text',100],
    ['frequencia','Frequência',['Contínua','Intermitente','Recorrente','Desconhecida']],
    ['evolucao','Evolução',['Melhorando','Estável','Piorando','Desconhecida']],
    ['lateralidade','Lateralidade',['Esquerda','Direita','Bilateral','Não se aplica','Desconhecida']],
    ['agravantes','Fatores agravantes','textarea',1200], ['atenuantes','Fatores atenuantes','textarea',1200],
    ['associados','Sintomas associados relatados','textarea',1200], ['observacoes','Observações do sintoma','textarea',1200]
  ];
  const contextFields = [
    ['alergias','Alergias conhecidas'], ['medicamentos_em_uso','Medicamentos em uso'],
    ['condicoes_preexistentes','Condições preexistentes'], ['historico_familiar','Histórico familiar'],
    ['cirurgias_anteriores','Cirurgias anteriores'], ['historico_lesoes','Histórico de lesões'],
    ['exposicoes','Exposições relevantes'], ['habitos','Hábitos relevantes'], ['observacoes','Observações do profissional']
  ];
  function detailRows(state,selected) {
    return selected.map(s=>({sintoma:s,...Object.fromEntries(Object.entries(own(state.details,s)||{}).map(([k,v])=>[k,k==='intensidade'&&hasValue(v)?Number(v):clean(v)]).filter(([,v])=>hasValue(v)))})).filter(row=>Object.keys(row).length>1);
  }
  function payload(state,selected) {
    const context = Object.fromEntries(Object.entries(state.context).map(([k,v])=>[k,clean(v)]).filter(([,v])=>hasValue(v)));
    return {caracterizacao_sintomas:detailRows(state,selected),contexto_clinico:Object.keys(context).length?context:null};
  }
  function valid(state,selected) {
    const rows = detailRows(state,selected);
    return rows.length<=200&&rows.every(x=>x.intensidade==null||(Number.isInteger(x.intensidade)&&x.intensidade>=0&&x.intensidade<=10));
  }
  function prune(state,selected) {
    const keys=Object.keys(state.details); if(keys.every(x=>selected.has(x)))return state;
    return {...state,details:Object.fromEntries(keys.filter(x=>selected.has(x)).map(x=>[x,state.details[x]]))};
  }
  function Editor({state,selected,onChange,disabled}) {
    const [mode,setMode]=useState('sintomas'),[chosen,setChosen]=useState('');
    const names=[...selected].sort((a,b)=>a.localeCompare(b,'pt-BR'));
    const current=names.includes(chosen)?chosen:names[0];
    const detail=own(state.details,current)||{};
    const recorded=payload(state,names);
    const onDetail=(key,value)=>onChange({...state,details:{...state.details,[current]:{...detail,[key]:value}}});
    const onContext=(key,value)=>onChange({...state,context:{...state.context,[key]:value}});
    function renderField([key,label,type,max]) {
      const value=detail[key]??'';
      const control=Array.isArray(type)?h('select',{value,disabled,onChange:e=>onDetail(key,e.target.value)},h('option',{value:''},'Não informado'),...type.map(opt=>h('option',{key:opt,value:opt},opt))):type==='textarea'?h('textarea',{value,disabled,maxLength:max,rows:2,placeholder:'Descreva apenas o que foi relatado',onChange:e=>onDetail(key,e.target.value)}):h('input',{type:type==='number'?'number':'text',min:type==='number'?0:undefined,max:type==='number'?10:undefined,step:type==='number'?1:undefined,maxLength:max,value,disabled,placeholder:key==='duracao'?'Ex.: 2 dias':'Opcional',onChange:e=>onDetail(key,e.target.value)});
      return h('label',{className:type==='textarea'?'c15-wide':undefined,key},h('span',null,label),control);
    }
    return h('details',{className:'card c15-editor'},h('summary',{className:'c15-summary'},h('span',null,h('strong',null,'Registro clínico complementar'),h('small',null,'Caracterização de sintomas e contexto do atendimento')),h('span',{className:'c15-chip'},`${recorded.caracterizacao_sintomas.length} sintoma(s) detalhado(s) · ${Object.keys(recorded.contexto_clinico||{}).length} campo(s) de contexto`)),
      h('div',{className:'c15-inner'},h('p',{className:'p141-note'},'Campos opcionais, registrados apenas nesta avaliação. Não alteram o índice de compatibilidade nem geram prescrição.'),
      h('div',{className:'c15-tabs','aria-label':'Seções do registro clínico'},h('button',{type:'button',className:'btn btn-secondary','aria-pressed':mode==='sintomas',onClick:()=>setMode('sintomas')},'Caracterização dos sintomas'),h('button',{type:'button',className:'btn btn-secondary','aria-pressed':mode==='contexto',onClick:()=>setMode('contexto')},'Contexto clínico')),
      disabled?h('p',{className:'p141-note'},'Selecione um paciente para editar o registro clínico.'):mode==='sintomas'?(!names.length?h('p',{className:'c15-empty'},'Selecione um ou mais sintomas na lista de avaliação para começar.'):h(React.Fragment,null,h('label',{className:'c15-select'},h('span',null,'Sintoma a detalhar'),h('select',{value:current,onChange:e=>setChosen(e.target.value)},...names.map(name=>h('option',{key:name,value:name},`${inicial(name)}${detailRows(state,[name]).length?' · preenchido':''}`)))),h('div',{className:'c15-form'},...symptomFields.map(renderField)),!valid(state,names)&&h('p',{role:'alert',className:'dash-erro'},'A intensidade deve ser inteira, de 0 a 10; até 200 sintomas podem ser detalhados.'),h('p',{className:'p141-note'},'Sintomas associados em texto livre não são adicionados à seleção automaticamente.'))):h(React.Fragment,null,h('p',{className:'p141-note'},'Registre o que foi informado; deixar em branco significa que a informação não foi registrada.'),h('div',{className:'c15-context'},...contextFields.map(([key,label])=>h('label',{key},h('span',null,label),h('textarea',{value:state.context[key]??'',rows:2,maxLength:2000,placeholder:'Não informado',onChange:e=>onContext(key,e.target.value)})))))));
  }
  function displayFields(item,fields){return h('dl',{className:'c15-read-grid'},...fields.filter(([key])=>hasValue(item[key])).map(([key,label])=>h('div',{key},h('dt',null,label),h('dd',null,String(item[key])))));}
  function Read({details,context}) {
    const rows=details||[], fields=context||{};
    return h('section',{className:'card c15-read'},h('h2',null,'Registro clínico complementar'),h('p',{className:'p141-note'},'Informações declaradas na avaliação; não utilizadas para calcular compatibilidade.'),h('h3',null,'Caracterização dos sintomas'),rows.length?h('div',{className:'c15-read-list'},...rows.map(row=>h('details',{key:row.sintoma,open:rows.length===1},h('summary',null,inicial(row.sintoma)),displayFields(row,symptomFields)))):h('p',{className:'p141-note'},'Nenhuma caracterização registrada.'),h('h3',null,'Contexto clínico'),Object.values(fields).some(hasValue)?displayFields(fields,contextFields):h('p',{className:'p141-note'},'Contexto não informado nesta avaliação.'));
  }
  const metrics=[['peso_kg','Peso','kg'],['altura_cm','Altura','cm'],['imc','IMC','kg/m²']];
  const format=v=>v==null?'—':new Intl.NumberFormat('pt-BR',{maximumFractionDigits:2}).format(v);
  const stamp=d=>new Date(d).toLocaleString('pt-BR');
  function Timeline({patientId}) {
    const [items,setItems]=useState(null),[error,setError]=useState(false),[retry,setRetry]=useState(0);
    useEffect(()=>{const c=new AbortController();setItems(null);setError(false);api.get(`/diagnostico/antropometria/${encodeURIComponent(patientId)}`,{signal:c.signal}).then(({data})=>{if(!c.signal.aborted)setItems(data)}).catch(()=>{if(!c.signal.aborted)setError(true)});return()=>c.abort()},[patientId,retry]);
    return h('section',{className:'card c15-timeline'},h('div',{className:'p141-title'},h('h2',null,'Evolução antropométrica'),h('small',null,'Até 50 avaliações com medidas')),
      error?h('div',{role:'alert'},'Não foi possível carregar a evolução. ',h('button',{className:'btn btn-secondary',onClick:()=>setRetry(x=>x+1)},'Tentar novamente')):!items?h('p',{role:'status'},'Carregando medidas…'):!items.length?h('p',{className:'p141-note'},'Nenhuma medida registrada para este paciente.'):h(React.Fragment,null,h('div',{className:'c15-metrics'},...metrics.map(([key,label,unit])=>{const recent=items.filter(x=>x.antropometria[key]!=null).slice(0,2),latest=recent[0],previous=recent[1],delta=latest&&previous?Math.round((latest.antropometria[key]-previous.antropometria[key])*100)/100:null;return h('div',{className:'c15-metric',key},h('span',null,label),h('strong',null,latest?`${format(latest.antropometria[key])} ${unit}`:'—'),h('small',null,latest?`Última medida: ${stamp(latest.data_hora)}`:'Sem medida'),h('b',null,delta==null?'Sem medida anterior':`Variação: ${delta>0?'+':''}${format(delta)} ${unit}`),previous&&h('small',null,`Comparada a ${stamp(previous.data_hora)}`));})),h('p',{className:'p141-note'},'A variação compara as duas últimas medidas disponíveis de cada campo. Não representa interpretação clínica.'),h('div',{className:'c15-table-wrap'},h('table',{className:'pac-tabela c15-table'},h('thead',null,h('tr',null,...['Data','Peso (kg)','Altura (cm)','IMC (kg/m²)','Avaliação'].map(x=>h('th',{key:x,scope:'col'},x)))),h('tbody',null,...items.map(item=>h('tr',{key:item.id},h('td',null,stamp(item.data_hora)),...metrics.map(([key])=>h('td',{key},format(item.antropometria[key]))),h('td',null,h('a',{href:`/historico/${encodeURIComponent(item.id)}`,className:'pac-link-nome'},'Consultar')))))))));
  }
  return {empty,payload,valid,prune,Editor,Read,Timeline};
}
