// Accessible patient workspace without altering the components of earlier versions.
const tabs=[['atendimentos','Atendimentos'],['medidas','Medidas'],['contexto','Contexto clínico'],['cadastro','Cadastro'],['exportacao','Exportação']];
const day=(value,next=false)=>{const [y,m,d]=value.split('-').map(Number);return new Date(y,m-1,d+(next?1:0)).toISOString();};

export function createPatientTabs(React,{Continuity,ContextHistory,Measurements}){
  const h=React.createElement,{useState,useRef,useId}=React;
  function ExportPanel({id,download}){
    const [inicio,setInicio]=useState(''),[fim,setFim]=useState(''),[limite,setLimite]=useState('25');
    const [contexto,setContexto]=useState(false),[confirm,setConfirm]=useState(false),[busy,setBusy]=useState(false),[error,setError]=useState(false),[done,setDone]=useState(false);
    const invalid=Boolean(inicio&&fim&&inicio>fim);
    function change(setter,value){setter(value);setConfirm(false);setDone(false);setError(false);}
    async function run(){
      if(!confirm||invalid||busy)return;
      setBusy(true);setError(false);setDone(false);
      try{
        const params=new URLSearchParams({confirmacao:'true',incluir_contexto:String(contexto),limite,...(inicio?{inicio:day(inicio)}:{}),...(fim?{fim:day(fim,true)}:{})});
        await download('/pacientes/'+encodeURIComponent(id)+'/prontuario/pdf?'+params,'acompanhamento-longitudinal.pdf');setDone(true);
      }catch{setError(true)}finally{setBusy(false);setConfirm(false)}
    }
    return h('section',{className:'card c15-timeline pt23-export','aria-label':'Exportação longitudinal'},
      h('h2',null,'Exportação do acompanhamento'),h('p',{className:'p141-note'},'Gere um PDF documental de avaliações salvas, com sintomas presentes e negados, medidas e origem. Não inclui dados de contato nem CPF. O contexto clínico é opcional.'),
      h('div',{className:'ct23-filters'},h('label',null,'Data inicial',h('input',{type:'date','aria-label':'Data inicial da exportação',value:inicio,disabled:busy,onChange:e=>change(setInicio,e.target.value)})),h('label',null,'Data final',h('input',{type:'date','aria-label':'Data final da exportação',value:fim,disabled:busy,onChange:e=>change(setFim,e.target.value)})),h('label',null,'Limite de avaliações',h('select',{value:limite,disabled:busy,onChange:e=>change(setLimite,e.target.value)},['10','25','50'].map(n=>h('option',{key:n,value:n},n+' mais recentes'))))),
      invalid&&h('p',{role:'alert',className:'dash-erro'},'A data inicial não pode ser posterior à final.'),
      h('label',{className:'pt23-check'},h('input',{type:'checkbox',checked:contexto,disabled:busy,onChange:e=>change(setContexto,e.target.checked)}),'Incluir contexto clínico relatado (alergias, medicamentos, antecedentes e anotações)'),
      h('p',{className:'pt23-warning'},'Documento confidencial. A instalação local não autentica profissionais; a confirmação abaixo registra uma declaração, não verifica identidade nem permissões. Utilize apenas dados fictícios nesta edição.'),
      h('label',{className:'pt23-check'},h('input',{type:'checkbox',checked:confirm,disabled:busy,onChange:e=>{setConfirm(e.target.checked);setDone(false);setError(false)}}),'Confirmo que posso exportar e armazenar este documento de demonstração.'),
      h('div',{className:'pt23-actions'},h('button',{className:'btn btn-primary',disabled:!confirm||invalid||busy,onClick:run},busy?'Gerando PDF…':'Exportar prontuário longitudinal (PDF)'),done&&h('span',{role:'status'},'PDF gerado. Guarde-o com cuidado.')),
      error&&h('p',{role:'alert',className:'dash-erro'},'Não foi possível gerar o PDF. Revise o período e tente novamente.'),
      h('p',{className:'p141-note'},'O botão Exportar PDF no cabeçalho da ficha continua disponível para a ficha de cadastro tradicional.'));
  }
  return function PatientTabs(props){
    const [active,setActive]=useState('atendimentos'),uid=useId(),refs=useRef({});
    function navigate(event,index){
      let next;if(event.key==='ArrowRight')next=(index+1)%tabs.length;else if(event.key==='ArrowLeft')next=(index+tabs.length-1)%tabs.length;else if(event.key==='Home')next=0;else if(event.key==='End')next=tabs.length-1;else return;
      event.preventDefault();const key=tabs[next][0];setActive(key);refs.current[key]?.focus();
    }
    const panels={atendimentos:h(React.Fragment,null,h(Continuity,{id:props.id}),props.historico),medidas:h(React.Fragment,null,h(Measurements,props),props.antropometria),contexto:h(ContextHistory,{id:props.id}),cadastro:props.cadastro,exportacao:h(ExportPanel,{id:props.id,download:props.download})};
    return h('div',{className:'pt23'},h('div',{role:'tablist','aria-label':'Seções da ficha do paciente',className:'pt23-tabs'},tabs.map(([key,label],index)=>h('button',{key,id:`${uid}-tab-${key}`,role:'tab',type:'button','aria-selected':active===key,'aria-controls':`${uid}-panel-${key}`,tabIndex:active===key?0:-1,ref:el=>{refs.current[key]=el},onClick:()=>setActive(key),onKeyDown:e=>navigate(e,index)},label))),
      tabs.map(([key])=>h('div',{className:'pt23-panel',role:'tabpanel',key,id:`${uid}-panel-${key}`,'aria-labelledby':`${uid}-tab-${key}`,hidden:active!==key,tabIndex:0},panels[key])));
  };
}
