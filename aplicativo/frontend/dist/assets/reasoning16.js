import {inicial} from "./rotulos201.js";
const synonyms = {"cefaleia": "dor de cabeça", "cefaleia intensa": "dor de cabeça intensa", "cefaleia latejante": "dor de cabeça latejante", "mialgia": "dor muscular", "artralgia": "dor articular", "edema articular": "inchaço articular", "dor retro-orbital": "dor atrás dos olhos"};
const concept = s => synonyms[s.toLowerCase()] ?? s.toLowerCase();
const number = new Intl.NumberFormat("pt-BR", {maximumFractionDigits: 2});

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
  function Evidence({result, denied=[]}) {
    const isDenied=s=>result.versao_motor==="19" ? denied.some(name=>concept(name)===concept(s)) : denied.includes(s);
    const absent=result.sintomas_faltantes.filter(isDenied);
    const unknown=result.sintomas_faltantes.filter(s=>!isDenied(s));
    return h("details", {className:"r16-panel"},
      h("summary", null, "Como o índice foi calculado?"),
      h("div", {className:"r16-content"},
        h("p", null, "Os sintomas selecionados somam ", h("b", null, number.format(result.pontuacao_bruta)),
          " de ", h("b", null, number.format(result.pontuacao_maxima)), " pontos possíveis para esta hipótese. Cada sintoma tem um peso no catálogo."),
        result.versao_motor==="19" && h("small",null,"Motor 19 · Termos equivalentes são agrupados pelo maior peso da ficha."),
        group("Sintomas selecionados que pontuaram", result.sintomas_correspondentes, "Nenhum."),
        group("Explicitamente negados nesta hipótese", absent, "Nenhum registrado."),
        group("Sintomas da hipótese sem informação", unknown, "Todos têm registro."),
        h("small", null, "Um sintoma sem registro pode estar presente ou ausente. O índice expressa compatibilidade com o catálogo e não estima a probabilidade de diagnóstico.")));
  }

  function Comparison({results}) {
    const [pair, setPair] = React.useState([0,1]);
    if (results.length < 2) return null;
    const [a,b] = pair.map(index => results[index]);
    const matches = new Set(b.sintomas_correspondentes);
    const first = new Set(a.sintomas_correspondentes);
    function select(slot) {
      return h("label", null, "Hipótese " + (slot+1), h("select", {
        value:pair[slot], onChange:event=>{
          const next=pair.slice();
          next[slot]=Number(event.target.value);
          setPair(next);
        }
      }, results.map((r,i)=>h("option", {key:i,value:i,disabled:i===pair[1-slot]},r.doenca))));
    }
    return h("details", {className:"r16-panel r16-compare"},
      h("summary", null, "Comparar duas hipóteses"),
      h("div", {className:"r16-content"},
        select(0), select(1),
        group("Sintomas selecionados que pontuam nas duas", a.sintomas_correspondentes.filter(s=>matches.has(s)), "Nenhum em comum."),
        group("Pontuam apenas em " + a.doenca, a.sintomas_correspondentes.filter(s=>!matches.has(s)), "Nenhum entre os selecionados."),
        group("Pontuam apenas em " + b.doenca, b.sintomas_correspondentes.filter(s=>!first.has(s)), "Nenhum entre os selecionados."),
        h("small", null, "A comparação considera somente estas duas hipóteses e os sintomas selecionados nesta avaliação.")));
  }
  return {Evidence, Comparison, Denied};
}
