import {createAdminUI} from './admin307.js';
export function createInsight(React,api){
  const h=React.createElement,S=React.useState,E=React.useEffect;
  const {PageHeader,Metrics}=createAdminUI(React);
  const day=x=>x.split('-').reverse().join('/');
  function Export({days}){
    const [confirmed,setConfirmed]=S(false);
    return h('section',{className:'card s25-item'},h('h2',null,'Exportação do resumo'),h('p',null,'Somente totais do período selecionado. Contagens de 1 a 4 são mostradas como intervalo pelo cuidado com a privacidade; não há garantia de anonimização.'),h('label',null,h('input',{type:'checkbox',checked:confirmed,onChange:e=>setConfirmed(e.target.checked)}),'Confirmo a exportação de dados administrativos fictícios'),confirmed&&h('div',{className:'s25-actions'},...['pdf','csv'].map(f=>h('a',{key:f,href:'/api/insight/exportar?confirmacao=true&dias='+days+'&formato='+f},'Baixar '+f.toUpperCase()))));
  }
  function Chart({data}){
    const [page,setPage]=S(0),size=15;
    const max=Math.max(1,...data.dias_atividade.flatMap(r=>[r.avaliacoes,r.marcacoes_criadas]));
    const visible=data.dias_atividade.slice(page*size,(page+1)*size),count=Math.ceil(data.dias_atividade.length/size);
    function bar(label,value,secondary){
      return h('div',null,h('span',null,label+': '+value),h('div',{className:'i27-track','aria-hidden':true},h('div',{className:'i27-bar'+(secondary?' i27-secondary':''),style:{width:(100*value/max)+'%'}})));
    }
    return h('section',{className:'card s25-item'},h('h2',null,'Registros por dia'),
      h('p',null,'Escala comum a todas as páginas: máximo '+max+'. Os valores também são apresentados em texto.'),
      h('div',{className:'i27-list',role:'list','aria-label':'Contagens diárias'},visible.map(r=>h('div',{className:'i27-day',key:r.data,role:'listitem'},h('strong',null,day(r.data)),bar('Avaliações',r.avaliacoes,false),bar('Marcações',r.marcacoes_criadas,true)))),
      h('div',{className:'s25-actions'},h('button',{className:'btn btn-secondary',disabled:page===0,onClick:()=>setPage(p=>p-1)},'Dias anteriores'),h('span',{role:'status'},'Página '+(page+1)+' de '+count+' · '+day(visible[0].data)+' a '+day(visible[visible.length-1].data)),h('button',{className:'btn btn-secondary',disabled:page+1>=count,onClick:()=>setPage(p=>p+1)},'Dias seguintes')));
  }
  return function Insight(){
    const [days,setDays]=S('30'),[data,setData]=S(null),[error,setError]=S(''),[revision,refresh]=S(0);
    E(()=>{const c=new AbortController();setData(null);setError('');api.get('/insight/atividade?dias='+days,{signal:c.signal}).then(r=>{if(!c.signal.aborted)setData(r.data)}).catch(()=>{if(!c.signal.aborted)setError('Não foi possível consultar a atividade.')});return()=>c.abort()},[days,revision]);
    const ready=data&&data.dias===Number(days);
    return h('section',{className:'dash s25 i27 a307-page a307-activity'},h(PageHeader,{kind:'insight',title:'Atividade de registros',description:'Acompanhe o volume de avaliações salvas e marcações manuais.'}),h('p',{className:'a307-admin-note'},'Contagens administrativas, não indicadores clínicos, epidemiológicos ou de urgência.'),
      h('div',{className:'card s25-filter'},h('label',null,'Período',h('select',{'aria-label':'Período',value:days,onChange:e=>{setData(null);setDays(e.target.value)}},['7','30','90'].map(n=>h('option',{key:n,value:n},n+' dias corridos')))),h('button',{className:'btn btn-secondary',onClick:()=>{setData(null);refresh(x=>x+1)}},'Atualizar')),
      error?h('p',{role:'alert'},error):!ready?h('p',{role:'status'},'Carregando…'):h(React.Fragment,null,
        h('section',{className:'card s25-item'},h('h2',null,'Resumo do período'),h('p',null,'Período UTC: '+day(data.dias_atividade[0].data)+' a '+day(data.dias_atividade.at(-1).data)+' (hoje parcial).'),h(Metrics,{items:[['Avaliações registradas',data.total_avaliacoes],['Marcações criadas',data.total_marcacoes_criadas]]})),
        h(Chart,{data,key:days+':'+revision}),h(Export,{days,key:days+':'+revision})),
      h('a',{href:'/turno'},'Consultar relatório de turno existente'));
  }
}
