import {docs} from "./protocolos185.js";
const norm=s=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
export function createProtocols(React){
 const h=React.createElement;
 return function Protocols(){
  const [query,set]=React.useState("");
  const words=norm(query.trim()).split(/\s+/);
  const items=docs.filter(([name])=>words.every(word=>norm(name).includes(word)));
  return h("section",{className:"farm17"},h("h2",null,"Protocolos do Ministério da Saúde"),
   h("p",null,"Pesquise por doença ou condição. Os títulos estão disponíveis offline. O documento oficial abre pela internet."),
   h("div",{className:"bib-filtros"},h("label",null,"Nome da condição",h("input",{type:"search",value:query,onChange:e=>set(e.target.value)}))),
   h("p",{role:"status"},items.length+" de "+docs.length+" referências"),
   h("ul",null,items.map(([name,url])=>h("li",{key:url,style:{marginBottom:"8px"}},h("a",{href:url,target:"_blank",rel:"noreferrer"},name)))));
 } }
