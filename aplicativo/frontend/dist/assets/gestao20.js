const digits = value => value.replace(/\D/g,"");
export function mask(field,value){
  const n=digits(value);
  if(field==="data_nascimento")return n.slice(0,8).replace(/^(\d{2})(\d)/,"$1/$2").replace(/^(\d{2}\/\d{2})(\d)/,"$1/$2");
  if(field==="cep")return n.slice(0,8).replace(/^(\d{5})(\d)/,"$1-$2");
  if(field==="cpf")return n.slice(0,11).replace(/^(\d{3})(\d)/,"$1.$2").replace(/^(\d{3}\.\d{3})(\d)/,"$1.$2").replace(/^(.*\.\d{3})(\d)/,"$1-$2");
  if(["telefone","celular","contato_emergencia_telefone"].includes(field)){
    const local=n.slice(2,11),first=local.length>8?5:4;
    return !n?"":n.length<=2?"("+n:"("+n.slice(0,2)+") "+local.slice(0,first)+(local.length>first?"-"+local.slice(first):"");
  }
  return value;
}
export function validBirth(s){
  if(!s)return true;
  const m=/^(\d{2})\/(\d{2})\/(\d{4})$/.exec(s);
  if(!m)return false;
  const d=new Date(+m[3],+m[2]-1,+m[1]);
  return d.getFullYear()===+m[3]&&d.getMonth()===+m[2]-1&&d.getDate()===+m[1]&&d<=new Date();
}
export function agePreview(s){
  if(!s||!validBirth(s))return "";
  const [d,m,y]=s.split("/").map(Number),now=new Date();
  const months=(now.getFullYear()-y)*12+now.getMonth()+1-m-(now.getDate()<d?1:0);
  const years=Math.floor(months/12);
  if(years)return years+(years===1?" ano":" anos");
  if(months)return months+(months===1?" mês":" meses");
  const days=Math.round((Date.UTC(now.getFullYear(),now.getMonth(),now.getDate())-Date.UTC(y,m-1,d))/86400000);
  return days+(days===1?" dia":" dias");
}
export function displayBirth(s){
  if(!s)return "";
  if(/^\d{8}$/.test(s))return s.slice(6)+"/"+s.slice(4,6)+"/"+s.slice(0,4);
  if(/^\d{4}-/.test(s))return s.split("-").reverse().join("/");
  return s.replace(/-/g,"/");
}
export function useCep(React,update){
  const [requested,setRequested]=React.useState(null),[status,setStatus]=React.useState("");
  React.useEffect(()=>{
    setStatus("");
    if(!requested||digits(requested.cep).length!==8)return;
    const ctrl=new AbortController();let active=true;
    const timer=setTimeout(()=>ctrl.abort(),8000);
    setStatus("Consultando CEP…");
    fetch("https://viacep.com.br/ws/"+digits(requested.cep)+"/json/",{signal:ctrl.signal,referrerPolicy:"no-referrer",credentials:"omit"})
      .then(r=>{if(!r.ok)throw Error();return r.json()}).then(data=>{
        if(!active)return;
        if(data.erro){setStatus("CEP não encontrado. Preencha manualmente.");return}
        update(prev=>{
          if(prev.cep!==requested.cep)return prev;
          const next={...prev};
          for(const [field,key] of Object.entries({endereco:"logradouro",bairro:"bairro",cidade:"localidade",estado:"uf"}))
            if(prev[field]===requested[field] && data[key])next[field]=data[key];
          return next;
        });
        setStatus("Consulta concluída. Confira o endereço.");
      }).catch(()=>{if(active)setStatus("Consulta indisponível. Preencha o endereço manualmente.")}).finally(()=>clearTimeout(timer));
    return ()=>{active=false;clearTimeout(timer);ctrl.abort()};
  },[requested,update]);
  return [setRequested,status];
}
export function createShift(React,api,download){
  const h=React.createElement;
  return function Shift(){
    const [rows,setRows]=React.useState([]),[note,setNote]=React.useState(""),[busy,setBusy]=React.useState(true),[msg,setMsg]=React.useState("");
    const open=rows.find(r=>!r.fim);
    const when=s=>new Date(s).toLocaleString("pt-BR");
    async function load(){const {data}=await api.get("/turno/registros");setRows(data);setNote(data.find(r=>!r.fim)?.pendencias||"")}
    React.useEffect(()=>{load().catch(()=>setMsg("Falha ao carregar os turnos.")).finally(()=>setBusy(false))},[]);
    async function action(a){
      setBusy(true);setMsg("");
      try{
        if(a==="abrir")await api.post("/turno/abrir");else await api.put("/turno/registros/"+open.id+"/"+a,{pendencias:note});
        await load();setMsg(a==="salvar"?"Pendências salvas.":a==="abrir"?"Turno aberto.":"Turno encerrado.");
      }catch{setMsg("Operação indisponível. Atualize a página e confira o turno.")}finally{setBusy(false)}
    }
    async function report(r,format){
      try{await download("/turno/registros/"+r.id+"/exportar?formato="+format,"turno-"+r.id+"."+format)}
      catch{setMsg("Falha ao baixar o relatório.")}
    }
    const btn=(label,fn)=>h("button",{type:"button",className:"btn btn-secondary",disabled:busy,onClick:fn},label);
    return h("section",{className:"card p141-turno"},h("h2",null,"Gestão de turnos"),open?h(React.Fragment,null,h("p",null,"Aberto em "+when(open.inicio)),h("a",{href:"/sentinel?turno_id="+open.id},"Marcações com evento neste turno"),h("label",{className:"pf-field"},"Pendências do turno",h("textarea",{maxLength:3000,value:note,onChange:e=>setNote(e.target.value)})),h("div",{className:"p141-actions"},btn("Salvar pendências",()=>action("salvar")),btn("Encerrar turno",()=>action("encerrar")))):btn("Abrir turno",()=>action("abrir")),h("p",{role:"status"},msg),
    rows.filter(r=>r.fim).map(r=>h("details",{key:r.id},h("summary",null,when(r.inicio)+" – "+when(r.fim)),h("p",null,r.pendencias||"Sem pendências registradas."),h("a",{href:"/sentinel?turno_id="+r.id},"Marcações com evento neste turno"),h("div",{className:"p141-actions"},btn("PDF do turno",()=>report(r,"pdf")),btn("CSV do turno",()=>report(r,"csv"))))));
  }
}
