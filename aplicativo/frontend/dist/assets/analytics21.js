import {inicial} from "./rotulos201.js";
import {createContinuity} from "./continuity23.js";
import {createContextHistory} from "./context-history23.js";
import {createPatientTabs} from "./patient-tabs23.js";
import {createDocumentation} from "./documentation24.js";
import {createSentinel} from "./sentinel25.js";
import {createManagement} from "./management26.js";
import {createInsight} from "./insight27.js";
import {createAdminUI} from "./admin307.js";

export function createAnalytics(React,api){
  const h=React.createElement;
  const Continuity=createContinuity(React,api);
  const ContextHistory=createContextHistory(React,api);
  const {RecordDocumentation,LibraryDocumentation}=createDocumentation(React,api);
  const labels={pontuaram:"Pontuaram nas hipóteses exibidas",em_fichas:"Presentes no catálogo, sem pontos nos resultados exibidos",sem_vinculo:"Apenas registrados · sem vínculo de pontuação"};
  function Use({data}){
    if(!data)return null;
    const p=data.proveniencia;
    return h("section",{className:"r16-panel"},h("div",{className:"r16-content"},
      h("h3",null,"Como os sintomas foram usados"),
      Object.entries(labels).map(([key,label])=>h("div",{key},h("strong",null,label),h("p",null,data[key].map(inicial).join(", ")||"Nenhum."))),
      h("small",null,"Sinônimos selecionados são mostrados como registrados e contam uma única vez no cálculo."),
      h("details",{className:"i24-provenance"},h("summary",null,"Rastreabilidade do registro"),p?
        h(React.Fragment,null,h("p",null,"Metadados registrados junto da avaliação. Identificam a origem local, não uma validação científica."),
          h("dl",{className:"i24-meta"},
            ...[["Formato do registro",p.formato],["Identificação técnica do motor",p.versao_motor?"Registrada":"Não registrada"],["Origem", "Catálogo local"],["Termos presentes registrados",p.termos_presentes],["Grupos equivalentes presentes",p.grupos_presentes],["Termos negados registrados",p.termos_negados],["Grupos equivalentes negados",p.grupos_negados]].map(([label,value])=>h("div",{key:label},h("dt",null,label),h("dd",null,String(value))))),
          h("dl",{className:"i24-hashes"},...[["Motor (SHA-256)",p.motor_sha256],["Catálogo (SHA-256)",p.catalogo_sha256],["Equivalências (SHA-256)",p.equivalencias_sha256]].map(([label,value])=>h("div",{key:label},h("dt",null,label),h("dd",null,h("code",null,value))))),
          h("small",null,"As impressões digitais identificam os arquivos locais carregados na inicialização; não comprovam fonte clínica individual nem acurácia.")):
        h("p",null,"Metadados de rastreabilidade não disponíveis neste registro anterior. Não foram atribuídos retroativamente.")),
      h(RecordDocumentation,{data:data.resumo_documental})));
  }
  const stamp=s=>new Date(s).toLocaleString("pt-BR");
  function Measurements({id}){
    const [rows,setRows]=React.useState(null),[error,setError]=React.useState(false),[retry,again]=React.useState(0);
    const [ctx,setCtx]=React.useState(""),[limit,setLimit]=React.useState(20);
    React.useEffect(()=>{
      const c=new AbortController();setRows(null);setError(false);
      api.get("/diagnostico/medicoes/"+encodeURIComponent(id),{signal:c.signal})
        .then(({data})=>{if(!c.signal.aborted)setRows(data)})
        .catch(()=>{if(!c.signal.aborted)setError(true)});
      return ()=>c.abort();
    },[id,retry]);
    function metric(type,unit){
      const matching=rows.filter(r=>r.tipo===type&&(!ctx||type==="Temperatura"||r.contexto===ctx));
      const item=matching[0];
      return h("div",{className:"c15-metric",key:type},h("span",null,type==="Glicemia"&&ctx?type+" · "+ctx:type),
        h("strong",null,item?item.valor.toLocaleString("pt-BR")+" "+unit:"—"),
        h("small",null,item?stamp(item.horario):"Sem medição registrada"));
    }
    const listed=(rows||[]).filter(r=>!ctx||r.tipo==="Temperatura"||r.contexto===ctx);
    return h("section",{className:"card c15-timeline"},h("h2",null,"Evolução de temperatura e glicemia"),
      error?h("button",{onClick:()=>again(retry+1)},"Falha na consulta. Tentar novamente"):!rows?h("p",{role:"status"},"Carregando medições…"):
      !rows.length?h("p",null,"Nenhuma medição registrada para este paciente."):h(React.Fragment,null,
      h("label",{className:"pf-field"},"Contexto da glicemia",h("select",{"aria-label":"Contexto da glicemia",value:ctx,onChange:e=>{setCtx(e.target.value);setLimit(20)}},
        ["","Jejum","Pós-prandial","Casual","Desconhecido"].map(c=>h("option",{key:c,value:c},c||"Todos")))),
      h("div",{className:"c15-metrics"},metric("Temperatura","°C"),metric("Glicemia","mg/dL")),
      h("div",{className:"c15-table-wrap"},h("table",{className:"pac-tabela c15-table"},h("thead",null,h("tr",null,
        ["Data e hora","Medição","Valor","Contexto e método","Avaliação"].map(k=>h("th",{key:k,scope:"col"},k)))),
        h("tbody",null,listed.slice(0,limit).map(r=>h("tr",{key:r.id+r.tipo},h("td",null,stamp(r.horario)),h("td",null,r.tipo),
          h("td",null,r.valor.toLocaleString("pt-BR")+(r.tipo==="Temperatura"?" °C":" mg/dL")),h("td",null,r.contexto?[r.contexto,r.metodo].join(" · "):"—"),
          h("td",null,h("a",{href:"/historico/"+encodeURIComponent(r.id)},"Consultar"))))))),
      listed.length>limit&&h("button",{className:"btn btn-secondary",onClick:()=>setLimit(limit+20)},"Ver mais medições"),
      h("small",null,"A temperatura usa o horário da avaliação. A glicemia usa o horário informado na medição.")));
  }
  const PatientTabs=createPatientTabs(React,{Continuity,ContextHistory,Measurements});
  const {Central,Mark}=createSentinel(React,api);
  const {ReviewIcon,ManagementIcon,InsightIcon}=createAdminUI(React);
  return {Use,Measurements:PatientTabs,LibraryDocumentation,SentinelCentral:Central,SentinelMark:Mark,Management:createManagement(React,api),Insight:createInsight(React,api),ReviewIcon,ManagementIcon,InsightIcon};
}
