import {inicial} from "./rotulos201.js";
const synonyms = {"cefaleia": "dor de cabeça", "cefaleia intensa": "dor de cabeça intensa", "cefaleia latejante": "dor de cabeça latejante", "mialgia": "dor muscular", "artralgia": "dor articular", "edema articular": "inchaço articular", "dor retro-orbital": "dor atrás dos olhos"};
const concept = s => {const term=s.trim().toLowerCase();return synonyms[term] ?? term;};
const number = new Intl.NumberFormat("pt-BR", {maximumFractionDigits: 2});

// Documentary partition of the already-saved lists, not a score calculation.
export function splitStoredTerms(result,denied=[],proveniencia=null){
    const persisted=result.versao_motor==="19"&&Array.isArray(proveniencia?.negados_normalizados);
    const normalized=persisted?proveniencia.negados_normalizados:result.versao_motor==="19"?denied.map(concept):denied;
    const negative=new Set(normalized);
    const matches=s=>result.versao_motor==="19"&&!persisted?negative.has(concept(s)):negative.has(s);
    const missing=result.sintomas_faltantes;
    return {negados:missing.filter(matches),semRegistro:missing.filter(s=>!matches(s)),origem:persisted?"gravada":result.versao_motor==="19"?"legado_equivalencias":"legado_literal"};
}

// A previous selection cannot reference indexes outside a replacement list.
export function validComparisonPair(pair,length){
    if(length<2)return null;
    return Array.isArray(pair)&&pair.length===2&&pair.every(i=>Number.isInteger(i)&&i>=0&&i<length)&&pair[0]!==pair[1]?pair:[0,1];
}

export function createReasoning(React) {
  const h = React.createElement;
  function group(title, values, empty) {
    return h("div", {className:"r16-group"}, h("strong", null, title),
      h("p", null, values.length ? values.map(inicial).join(", ") : empty));
  }

  function Denied({catalog, present, value, onChange, disabled}) {
    const excluded=new Set([...present,...value].map(concept));
    return h("details", {className:"r16-panel"},
      h("summary", null, "Sintomas explicitamente negados (" + value.length + ")"),
      h("div", {className:"r16-content"},
        h("label",null,"Adicionar sintoma negado",h("select",{
          value:"",disabled:disabled || value.length>=200,
          onChange:e=>onChange([...value,e.target.value])
        }, h("option",{value:""},"Escolha um sintoma do catálogo"),
          catalog.filter(s=>!excluded.has(concept(s))).map(s=>h("option",{key:s,value:s},inicial(s))))),
        value.map(s=>h("button",{key:s,type:"button",className:"btn btn-secondary",disabled,onClick:()=>onChange(value.filter(x=>x!==s))},"Remover: "+inicial(s))),
        h("small",null,"Registre aqui somente o que foi perguntado e negado. A pontuação usa os sintomas presentes.")));
  }
  function Evidence({result, denied=[], proveniencia=null}) {
    const {negados:absent,semRegistro:unknown,origem}=splitStoredTerms(result,denied,proveniencia);
    return h("details", {className:"r16-panel"},
      h("summary", null, "Como o índice foi calculado?"),
      h("div", {className:"r16-content"},
        h("p", null, "Pontuação registrada nesta avaliação: ", h("b", null, number.format(result.pontuacao_bruta)),
          " de ", h("b", null, number.format(result.pontuacao_maxima)), " pontos do catálogo para esta hipótese."),
        result.versao_motor==="19" && h("small",null,"Motor 19 · Termos equivalentes são agrupados pelo maior peso da ficha."),
        !result.versao_motor && h("small",null,"Versão do motor não informada neste registro."),
        group("Sintomas selecionados que pontuaram", result.sintomas_correspondentes, "Nenhum."),
        group("Explicitamente negados nesta hipótese", absent, "Nenhum registrado."),
        group("Sintomas da hipótese sem informação", unknown, "Nenhum item nesta lista gravada."),
        h("small",{className:"r16-origin"},origem==="gravada"?"Apresentação baseada nas equivalências gravadas na avaliação.":origem==="legado_equivalencias"?"Registro anterior: apresentação com o vocabulário compatível disponível, sem metadado de equivalência gravado.":"Registro anterior: apresentação literal, sem metadado de equivalência gravado."),
        h("small", null, "Um sintoma sem registro pode estar presente ou ausente. O índice expressa compatibilidade com o catálogo e não estima a probabilidade de diagnóstico.")));
  }

  function Comparison({results}) {
    const [pair, setPair] = React.useState([0,1]);
    const active=validComparisonPair(pair,results.length);
    React.useEffect(()=>{if(active&&(active[0]!==pair[0]||active[1]!==pair[1]))setPair(active);},[results.length,pair[0],pair[1]]);
    if (!active) return null;
    const [a,b] = active.map(index => results[index]);
    const matches = new Set(b.sintomas_correspondentes);
    const first = new Set(a.sintomas_correspondentes);
    function select(slot) {
      return h("label", null, "Hipótese " + (slot+1), h("select", {
        value:active[slot], onChange:event=>{
          const next=active.slice();
          next[slot]=Number(event.target.value);
          setPair(next);
        }
      }, results.map((r,i)=>h("option", {key:i,value:i,disabled:i===active[1-slot]},r.doenca))));
    }
    return h("details", {className:"r16-panel r16-compare"},
      h("summary", null, "Comparar duas hipóteses"),
      h("div", {className:"r16-content"},
        select(0), select(1),
        group("Sintomas selecionados que pontuam nas duas", a.sintomas_correspondentes.filter(s=>matches.has(s)), "Nenhum em comum."),
        group("Pontuam apenas em " + a.doenca, a.sintomas_correspondentes.filter(s=>!matches.has(s)), "Nenhum entre os selecionados."),
        group("Pontuam apenas em " + b.doenca, b.sintomas_correspondentes.filter(s=>!first.has(s)), "Nenhum entre os selecionados."),
        h("small", null, "A comparação usa somente as listas de termos correspondentes gravadas neste atendimento. Não recalcula pontuações nem estabelece prioridade ou diagnóstico.")));
  }
  return {Evidence, Comparison, Denied};
}
