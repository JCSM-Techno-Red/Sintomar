// Documentary structure and optional field presence only; no clinical recommendations.
export function createDocumentation(React,api){
  const h=React.createElement,{useState,useEffect}=React;
  const labels={peso:'Peso',altura:'Altura',temperatura:'Temperatura',glicemia:'Glicemia'};
  const declared=value=>value?value.split('-').reverse().join('/'):'Não informada';
  function metrics(rows){return h('dl',{className:'i24-meta'},rows.map(([name,value])=>h('div',{key:name},h('dt',null,name),h('dd',null,String(value)))));}
  function RecordDocumentation({data}){
    const found=data?.medidas_registradas||[],missing=Object.keys(labels).filter(k=>!found.includes(k));
    return h('details',{className:'i24-provenance i24-record'},h('summary',null,'Informações documentais registradas'),data?
      h(React.Fragment,null,h('p',null,'Resumo de preenchimento de campos opcionais. Não estabelece completude clínica, prioridade, normalidade ou recomendação.'),
        metrics([['Caracterizações de sintomas registradas',data.caracterizacoes_registradas],['Campos de contexto registrados',`${data.campos_contexto_registrados} de 9`],['Regiões do mapa registradas',data.regioes_mapa_registradas],['Medidas registradas',found.map(k=>labels[k]).join(', ')||'Sem registro']]),
        h('p',null,h('b',null,'Medidas sem registro: '),missing.map(k=>labels[k]).join(', ')||'Nenhuma neste conjunto.'),
        h('small',null,'Campos sem preenchimento não são necessariamente informações ausentes clinicamente; este painel não indica que devam ser preenchidos.')):
      h('p',null,'Resumo documental não armazenado neste registro anterior. Não foi preenchido retroativamente.'),
      h('p',null,'A biblioteca de referências é separada da base de pontuação. ',h('a',{href:'/biblioteca'},'Consultar documentação da biblioteca')));
  }
  function LibraryDocumentation(){
    const [open,setOpen]=useState(false),[data,setData]=useState(null),[error,setError]=useState(false),[retry,setRetry]=useState(0);
    useEffect(()=>{
      if(!open)return;
      const c=new AbortController();setError(false);setData(null);
      api.get('/biblioteca/documentacao',{signal:c.signal}).then(({data})=>{if(!c.signal.aborted)setData(data)}).catch(()=>{if(!c.signal.aborted)setError(true)});
      return ()=>c.abort();
    },[open,retry]);
    return h('details',{className:'r16-panel i24-library',onToggle:e=>setOpen(e.currentTarget.open)},h('summary',null,'Documentação e origem dos acervos'),
      h('div',{className:'r16-content'},h('p',null,'O catálogo de pontuação e a biblioteca documental são acervos distintos. Uma referência da biblioteca não comprova a origem de uma regra ou hipótese do motor.'),
        !open?null:error?h('p',{role:'alert'},'Não foi possível carregar o inventário. ',h('button',{className:'btn btn-secondary',onClick:()=>setRetry(x=>x+1)},'Tentar novamente')):!data?h('p',{role:'status'},'Carregando inventário documental…'):
        h(React.Fragment,null,
          h('h3',null,'Base de pontuação local'),metrics([['Fichas do motor',data.fichas_motor],['Com campo explícito de fonte',data.fichas_motor_com_fonte_explicita]]),
          h('p',{className:'i24-note'},'Vínculo individual entre as referências da biblioteca e as regras de pontuação: não verificado.'),
          h('h3',null,'Biblioteca documental'),metrics([['Fichas existentes',data.fichas_biblioteca],['Com fonte preenchida',data.biblioteca_com_fonte],['Com URL em formato válido',data.biblioteca_com_url],['Com origem preenchida',data.biblioteca_com_origem],['Com data declarada',data.biblioteca_com_data],['Com os três metadados',data.biblioteca_metadados_completos]]),
          h('small',null,'Datas declaradas: '+declared(data.data_declarada_min)+' a '+declared(data.data_declarada_max)+'.'),
          h('p',{className:'i24-note'},'Verificação estrutural local apenas. URLs, datas e fontes não foram verificadas externamente nesta consulta; metadados preenchidos não significam validade científica.'))));
  }
  return {RecordDocumentation,LibraryDocumentation};
}
