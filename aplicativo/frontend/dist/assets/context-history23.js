// Read-only projection of context already documented in each saved assessment.
const categories=[['todas','Todas as informações'],['alergias','Alergias'],['medicamentos','Medicamentos informados'],['antecedentes','Antecedentes'],['exposicoes_habitos','Exposições e hábitos'],['anotacoes','Anotações profissionais']];
const fields={alergias:'Alergias relatadas',medicamentos_em_uso:'Medicamentos informados',condicoes_preexistentes:'Condições preexistentes',historico_familiar:'Histórico familiar',cirurgias_anteriores:'Cirurgias anteriores',historico_lesoes:'Histórico de lesões',exposicoes:'Exposições relevantes',habitos:'Hábitos relevantes',observacoes:'Observações do profissional'};
const stamp=iso=>new Date(iso).toLocaleString('pt-BR');
const boundary=(date,next=false)=>{const [y,m,d]=date.split('-').map(Number);return new Date(y,m-1,d+(next?1:0)).toISOString();};

export function createContextHistory(React,api){
  const h=React.createElement,{useEffect,useState}=React;
  return function ContextHistory({id}){
    const [data,setData]=useState(null),[error,setError]=useState(false),[retry,setRetry]=useState(0);
    const [category,setCategory]=useState('todas'),[inicio,setInicio]=useState(''),[fim,setFim]=useState(''),[pagina,setPagina]=useState(1);
    const invalid=Boolean(inicio&&fim&&inicio>fim),limit=20;
    function change(setter,value){setter(value);setPagina(1);}
    useEffect(()=>{
      const controller=new AbortController();setData(null);setError(false);
      if(invalid)return ()=>controller.abort();
      const params={categoria:category,pagina,limite:limit,...(inicio?{inicio:boundary(inicio)}:{}),...(fim?{fim:boundary(fim,true)}:{})};
      api.get('/diagnostico/continuidade/'+encodeURIComponent(id)+'/contexto',{params,signal:controller.signal})
        .then(({data})=>{if(!controller.signal.aborted)setData(data)}).catch(()=>{if(!controller.signal.aborted)setError(true)});
      return ()=>controller.abort();
    },[id,category,inicio,fim,pagina,retry,invalid]);
    return h('section',{className:'card c15-timeline ctx23','aria-label':'Histórico do contexto clínico'},
      h('div',{className:'p141-title'},h('h2',null,'Histórico do contexto clínico'),h('small',null,'V23 · Continuity')),
      h('p',{className:'p141-note'},'Declarações como registradas nas avaliações. Não constituem uma lista confirmada de condições, alergias ou medicamentos atuais; confirme as informações com o profissional responsável.'),
      h('div',{className:'ct23-filters'},
        h('label',null,'Categoria',h('select',{'aria-label':'Categoria do contexto',value:category,onChange:e=>change(setCategory,e.target.value)},categories.map(([key,label])=>h('option',{key,value:key},label)))),
        h('label',null,'Data inicial',h('input',{type:'date','aria-label':'Data inicial do contexto',value:inicio,onChange:e=>change(setInicio,e.target.value)})),
        h('label',null,'Data final',h('input',{type:'date','aria-label':'Data final do contexto',value:fim,onChange:e=>change(setFim,e.target.value)})),
        h('button',{className:'btn btn-secondary',onClick:()=>{setCategory('todas');setInicio('');setFim('');setPagina(1)}},'Limpar filtros do contexto')),
      invalid?h('p',{role:'alert',className:'dash-erro'},'A data inicial não pode ser posterior à final.'):error?h('div',{role:'alert'},'Não foi possível consultar o histórico do contexto. ',h('button',{className:'btn btn-secondary',onClick:()=>setRetry(x=>x+1)},'Tentar novamente')):!data?h('p',{role:'status'},'Carregando histórico do contexto…'):
      h(React.Fragment,null,
        h('p',{className:'ct23-count',role:'status'},`${data.total_com_registro} avaliação(ões) com registro na categoria · ${data.avaliadas} de ${data.total_avaliacoes} avaliadas no período`),
        h('p',{className:'ctx23-window'},'Consulta das até 500 avaliações mais recentes do período. Campos sem preenchimento não são mostrados; não ter registro não significa ausência.'),
        !data.itens.length?h('p',{className:'c15-empty'},'Nenhuma declaração registrada nesta amostra para os filtros selecionados.'):
        h(React.Fragment,null,h('ul',{className:'ct23-list ctx23-list'},data.itens.map(item=>h('li',{key:item.avaliacao_id,className:'ct23-item'},
          h('div',{className:'ct23-item-head'},h('strong',null,stamp(item.data_hora)),h('a',{href:'/historico/'+encodeURIComponent(item.avaliacao_id)},'Abrir avaliação de origem')),
          h('dl',{className:'ctx23-fields'},item.campos.map(field=>h('div',{key:field.campo},h('dt',null,fields[field.campo]||field.campo),h('dd',null,field.texto))))))),
          h('div',{className:'ct23-paging'},h('button',{className:'btn btn-secondary',disabled:pagina===1,onClick:()=>setPagina(p=>p-1)},'Anterior'),h('span',null,`Página ${pagina} de ${Math.max(1,Math.ceil(data.total_com_registro/limit))}`),h('button',{className:'btn btn-secondary',disabled:pagina*limit>=data.total_com_registro,onClick:()=>setPagina(p=>p+1)},'Próxima')))));
  };
}
