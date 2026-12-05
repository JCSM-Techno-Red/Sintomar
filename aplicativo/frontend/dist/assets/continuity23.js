import {inicial} from './rotulos201.js';

// Documentary longitudinal view. No scoring or interpretation of measurements.
export function createContinuity(React, api) {
  const h=React.createElement, {useState,useEffect,useRef}=React;
  const when=iso=>new Date(iso).toLocaleString('pt-BR');
  const fmt=v=>v==null?'—':new Intl.NumberFormat('pt-BR',{maximumFractionDigits:2}).format(v);
  const text=items=>items.length?items.map(inicial).join(', '):'Sem registro';
  const day=(value,next=false)=>{const [y,m,d]=value.split('-').map(Number);return new Date(y,m-1,d+(next?1:0)).toISOString();};
  const measurements=[['Peso (kg)',r=>r.antropometria?.peso_kg],['Altura (cm)',r=>r.antropometria?.altura_cm],['IMC (kg/m²)',r=>r.antropometria?.imc],['Temperatura (°C)',r=>r.temperatura_c],['Glicemia (mg/dL)',r=>r.glicemia?.valor]];
  function Comparison({data}){
    const a=data.primeira,b=data.segunda;
    const rows=[...measurements.map(([label,get])=>[label,fmt(get(a)),fmt(get(b))]),
      ['Contexto de glicemia',a.glicemia?.contexto||'—',b.glicemia?.contexto||'—'],
      ['Tipo de glicemia',a.glicemia?.tipo||'—',b.glicemia?.tipo||'—'],
      ['Horário de glicemia',a.glicemia?when(a.glicemia.horario):'—',b.glicemia?when(b.glicemia.horario):'—'],
      ['Sintomas presentes',text(a.sintomas),text(b.sintomas)],
      ['Sintomas negados',text(a.sintomas_negados),text(b.sintomas_negados)],
      ['Regiões marcadas',String(a.regioes_mapa_corporal),String(b.regioes_mapa_corporal)]];
    return h('section',{className:'ct23-comparison','aria-label':'Comparação de avaliações'},
      h('h3',null,'Comparação de avaliações'),h('p',{className:'p141-note'},'Valores como registrados em cada atendimento. Um campo ausente não significa resultado normal ou sintoma negado. Glicemias de contextos diferentes não são equivalentes.'),
      h('div',{className:'ct23-scroll'},h('table',{className:'pac-tabela ct23-table'},h('thead',null,h('tr',null,h('th',{scope:'col'},'Registro'),...[a,b].map((r,i)=>h('th',{key:r.id,scope:'col'},`${i+1}ª · ${when(r.data_hora)}`,h('br'),h('a',{href:'/historico/'+encodeURIComponent(r.id)},'Abrir avaliação'))))),h('tbody',null,rows.map(([label,x,y])=>h('tr',{key:label},h('th',{scope:'row'},label),h('td',null,x),h('td',null,y)))))));
  }
  return function Continuity({id}){
    const [data,setData]=useState(null),[error,setError]=useState(false),[retry,setRetry]=useState(0);
    const [inicio,setInicio]=useState(''),[fim,setFim]=useState(''),[pagina,setPagina]=useState(1);
    const [selected,setSelected]=useState([]),[comparison,setComparison]=useState(null),[compareError,setCompareError]=useState(false),[comparing,setComparing]=useState(false);
    const compareAbort=useRef(null);
    const invalid=Boolean(inicio&&fim&&inicio>fim),limit=20;
    function change(setter,value){setter(value);setPagina(1);setSelected([]);setComparison(null);setCompareError(false);}
    useEffect(()=>{
      const controller=new AbortController();setData(null);setError(false);
      if(invalid)return ()=>controller.abort();
      const params={pagina,limite:limit,...(inicio?{inicio:day(inicio)}:{}),...(fim?{fim:day(fim,true)}:{})};
      api.get('/diagnostico/continuidade/'+encodeURIComponent(id),{params,signal:controller.signal})
        .then(({data})=>{if(!controller.signal.aborted)setData(data)}).catch(()=>{if(!controller.signal.aborted)setError(true)});
      return ()=>controller.abort();
    },[id,pagina,inicio,fim,retry,invalid]);
    useEffect(()=>{
      setComparison(null);setCompareError(false);setComparing(false);
      return ()=>compareAbort.current?.abort();
    },[id,selected]);
    const toggle=r=>setSelected(prev=>prev.some(x=>x.id===r.id)?prev.filter(x=>x.id!==r.id):prev.length<2?[...prev,{id:r.id,data_hora:r.data_hora}]:prev);
    const chosen=selected.map(x=>x.id);
    async function compare(){
      if(selected.length!==2)return;
      compareAbort.current?.abort();const controller=new AbortController();compareAbort.current=controller;
      setComparing(true);setCompareError(false);setComparison(null);
      try{const {data}=await api.get('/diagnostico/continuidade/'+encodeURIComponent(id)+'/comparacao',{params:{primeira:chosen[0],segunda:chosen[1]},signal:controller.signal});if(!controller.signal.aborted)setComparison(data)}catch{if(!controller.signal.aborted)setCompareError(true)}finally{if(!controller.signal.aborted)setComparing(false)}
    }
    return h('section',{className:'card c15-timeline ct23','aria-label':'Acompanhamento longitudinal'},
      h('div',{className:'p141-title'},h('h2',null,'Linha do tempo de atendimentos'),h('small',null,'V23 · Continuity')),
      h('p',{className:'p141-note'},'Explore registros efetivamente salvos deste paciente, sem alterar avaliações anteriores.'),
      h('div',{className:'ct23-filters'},h('label',null,'Data inicial',h('input',{type:'date',value:inicio,onChange:e=>change(setInicio,e.target.value)})),h('label',null,'Data final',h('input',{type:'date',value:fim,onChange:e=>change(setFim,e.target.value)})),h('button',{className:'btn btn-secondary',onClick:()=>{change(setInicio,'');setFim('')}},'Limpar período')),
      invalid?h('p',{role:'alert',className:'dash-erro'},'A data inicial não pode ser posterior à final.'):error?h('p',{role:'alert'},'Não foi possível carregar a linha do tempo. ',h('button',{className:'btn btn-secondary',onClick:()=>setRetry(x=>x+1)},'Tentar novamente')):!data?h('p',{role:'status'},'Carregando atendimentos…'):
      h(React.Fragment,null,h('p',{role:'status',className:'ct23-count'},`${data.total} avaliação(ões) no período`),
        !data.itens.length?h('p',{className:'c15-empty'},'Nenhuma avaliação registrada neste período.'):
        h(React.Fragment,null,h('ul',{className:'ct23-list'},data.itens.map(r=>{
          const select=chosen.includes(r.id),hasMeasurements=r.antropometria||r.temperatura_c!=null||r.glicemia;
          return h('li',{key:r.id,className:'ct23-item'},h('div',{className:'ct23-item-head'},h('strong',null,when(r.data_hora)),h('a',{href:'/historico/'+encodeURIComponent(r.id)},'Abrir avaliação')),
            h('p',null,h('b',null,'Presentes: '),text(r.sintomas)),h('p',null,h('b',null,'Negados: '),text(r.sintomas_negados)),
            h('div',{className:'ct23-meta'},h('span',null,`${r.regioes_mapa_corporal} região(ões) no mapa`),hasMeasurements&&h('span',null,'Com medidas registradas')),
            h('label',{className:'ct23-choice'},h('input',{type:'checkbox',checked:select,disabled:comparing||(!select&&selected.length>=2),onChange:()=>toggle(r),'aria-label':`Selecionar avaliação de ${when(r.data_hora)} para comparação`}), 'Selecionar para comparação'));
        })),h('div',{className:'ct23-paging'},h('button',{className:'btn btn-secondary',disabled:pagina===1||comparing,onClick:()=>setPagina(p=>p-1)},'Anterior'),h('span',null,`Página ${pagina} de ${Math.max(1,Math.ceil(data.total/limit))}`),h('button',{className:'btn btn-secondary',disabled:pagina*limit>=data.total||comparing,onClick:()=>setPagina(p=>p+1)},'Próxima'))),
        h('div',{className:'ct23-compare-actions'},h('span',{role:'status'},`${selected.length} de 2 avaliações selecionadas`),selected.length>0&&h('button',{className:'btn btn-secondary',disabled:comparing,onClick:()=>setSelected([])},'Limpar seleção'),h('button',{className:'btn btn-primary',disabled:selected.length!==2||comparing,onClick:compare},comparing?'Carregando…':'Comparar avaliações')),
        selected.length>0&&h('p',{className:'ct23-count'},selected.map((r,i)=>`${i+1}ª: ${when(r.data_hora)}`).join(' · ')),
        compareError&&h('p',{role:'alert',className:'dash-erro'},'Não foi possível comparar as avaliações.'),comparison&&h(Comparison,{data:comparison}),
        h('section',{className:'ct23-recurrence'},h('h3',null,'Sintomas recorrentes registrados'),h('p',{className:'p141-note'},`${data.amostra_recorrencia} de ${data.total} avaliações analisadas (até as 500 mais recentes do período). Contagens por termo registrado, sem agrupar sinônimos ou interpretar ausência de informação.`),
          !data.recorrentes.length?h('p',null,'Nenhum termo presente em duas ou mais avaliações desta amostra.'):h('div',{className:'ct23-scroll'},h('table',{className:'pac-tabela ct23-table'},h('thead',null,h('tr',null,...['Sintoma','Presente','Negado'].map(t=>h('th',{key:t,scope:'col'},t)))),h('tbody',null,data.recorrentes.map(r=>h('tr',{key:r.nome},h('th',{scope:'row'},inicial(r.nome)),h('td',null,r.presentes),h('td',null,r.negados)))))))));
  };
}
