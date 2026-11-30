import {inicial} from "./rotulos201.js";
import {entries} from "./indice17.js?v=185";

const documents = [
  {id:"has", title:"Hipertensão arterial sistêmica", version:"PCDT de 2025", page:51, url:"https://www.gov.br/saude/pt-br/assuntos/pcdt/h/hipertensao-arterial-sistemica.pdf/@@download/file"},
  {id:"dm", title:"Diabetes tipo 2", version:"PCDT de 2026", page:62,
   url:"https://www.gov.br/saude/pt-br/assuntos/pcdt/d/diabete-melito-tipo-2.pdf/@@download/file"},
  {id:"ic", title:"Insuficiência cardíaca com fração de ejeção reduzida", version:"PCDT de 2024", page:24,
   url:"https://www.gov.br/saude/pt-br/assuntos/pcdt/i/insuficiencia-cardiaca-com-fracao-de-ejecao-reduzida/@@download/file"}
];
const localSource="/assets/rename-2024-2ed.pdf";
const normalize=s=>s.toLocaleLowerCase("pt-BR").normalize("NFD").replace(/[\u0300-\u036f]/g,"");
export function createLibrary(React) {
  const h=React.createElement;
  function link(url,text){return h("a",{href:url,target:"_blank",rel:"noreferrer"},text)}
  return function Library(){
    const [query,setQuery]=React.useState("");
    const [filters,setFilters]=React.useState([]);
    const [selected,setSelected]=React.useState("");
    const words=normalize(query).trim().split(/\s+/);
    const found=entries.filter(r=>filters.every(id=>r.docs.includes(id)) &&
      words.every(w=>normalize(r.name+" "+r.code).includes(w)));
    const current=found.find(r=>r.name===selected) || found[0];
    function toggle(id){setFilters(prev=>prev.includes(id)?prev.filter(k=>k!==id):[...prev,id])}
    return h("section",{className:"farm17"},
      h("h2",null,"Pesquisa farmacológica"),
      h("p",null,"Consulte 152 princípios ativos selecionados da Rename 2024. ",
        link(localSource,"Abrir a edição completa em PDF")),
      h("div",{className:"bib-filtros"},h("label",null,"Princípio ativo ou código ATC",
        h("input",{type:"search",value:query,placeholder:"Ex.: metformina",onChange:e=>setQuery(e.target.value)}))),
      h("fieldset",null,h("legend",null,"Filtrar por protocolos clínicos"),
        documents.map(d=>h("label",{key:d.id},h("input",{type:"checkbox",checked:filters.includes(d.id),onChange:()=>toggle(d.id)}),d.title))),
      h("p",{className:"p141-note"},"Ao marcar várias condições, aparecem apenas os nomes indexados em todos os protocolos selecionados. Cada documento tem critérios próprios de elegibilidade e de associação com outros tratamentos."),
      h("p",{role:"status",className:"bib-contagem"},found.length+" de "+entries.length+" princípios ativos"),
      current?h("div",{className:"bib-paineis"},
        h("nav",{"aria-label":"Resultados farmacológicos"},found.map(r=>h("button",{type:"button",key:r.name,"aria-current":r===current?"true":undefined,onClick:()=>setSelected(r.name)},inicial(r.name)))),
        h("article",{"aria-label":"Ficha farmacológica"},
          h("span",{className:"bib-grupo"},"RENAME 2024 · 2ª edição"),
          h("h3",null,inicial(current.name)),
          h("p",null,"Código ATC na apresentação consultada: "+current.code),
          link(localSource+"#page="+current.page,"Consultar a tabela · página "+(current.page-1)+" da publicação"),
          h("h4",null,"Protocolos com vínculo documentado"),
          current.docs.length?documents.filter(d=>current.docs.includes(d.id)).map(d=>
            h("p",{key:d.id},link(d.url+"#page="+d.page,d.title+" · "+d.version+" · PDF, página "+d.page))):
            h("p",null,"Nenhum vínculo indexado nos protocolos desta edição."),
          h("small",null,"Conferência documental em 29/11/2026. Os links dos protocolos exigem internet."))):
        h("div",{className:"bib-vazio"},h("p",null,"Nenhuma referência corresponde à busca e aos filtros."),
          h("button",{type:"button",className:"btn btn-secondary",onClick:()=>{setQuery("");setFilters([])}},"Limpar busca e filtros")));
  }
}
