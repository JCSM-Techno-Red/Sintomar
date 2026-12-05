import {createAdminUI} from './admin307.js';
export function createManagement(React,api){
  const h=React.createElement,S=React.useState,E=React.useEffect;
  const {PageHeader,Metrics}=createAdminUI(React);
  const date=x=>new Date(x).toLocaleString('pt-BR');
  function AuditSummary(){
    const [days,setDays]=S('30'),[data,setData]=S(null),[err,setErr]=S(''),[rev,refresh]=S(0);
    E(()=>{const c=new AbortController();setData(null);setErr('');api.get('/management/auditoria-resumo?dias='+days,{signal:c.signal}).then(r=>{if(!c.signal.aborted)setData(r.data)}).catch(()=>{if(!c.signal.aborted)setErr('Não foi possível consultar os registros.')});return()=>c.abort()},[days,rev]);
    return h('section',{className:'card s25-item a307-wide'},h('h2',null,'Atividade administrativa registrada'),h('p',null,'Contagens de eventos registrados, não de todos os erros do sistema. Não incluem informações de pacientes.'),
      h('div',{className:'s25-filter'},h('label',null,'Período da auditoria',h('select',{'aria-label':'Período da auditoria',value:days,onChange:e=>setDays(e.target.value)},['7','30','90'].map(n=>h('option',{key:n,value:n},'Últimos '+n+' dias')))),h('button',{className:'btn btn-secondary',onClick:()=>refresh(x=>x+1)},'Atualizar atividade')),
      err?h('p',{role:'alert'},err):!data?h('p',{role:'status'},'Carregando…'):h(Metrics,{items:[['Operações registradas',data.operacoes_registradas],['Operações sem sucesso',data.operacoes_sem_sucesso],['Backups registrados',data.backups_registrados],['Backups sem sucesso',data.backups_sem_sucesso]]}));
  }
  return function Management(){
    const [status,setStatus]=S(null),[error,setError]=S(''),[update,refresh]=S(0),[integrity,setIntegrity]=S(''),[checking,setChecking]=S(false);
    E(()=>{const ctrl=new AbortController();setStatus(null);setError('');api.get('/management/status',{signal:ctrl.signal}).then(r=>{if(!ctrl.signal.aborted)setStatus(r.data)}).catch(()=>{if(!ctrl.signal.aborted)setError('Não foi possível consultar a gestão local.')});return()=>ctrl.abort()},[update]);
    async function check(){setChecking(true);setIntegrity('');try{const {data}=await api.get('/management/integridade');setIntegrity(data.resultado==='ok'?'Verificação rápida SQLite: nenhuma inconsistência encontrada.':'Verificação rápida: inconsistência encontrada. Preserve uma cópia e solicite suporte.')}catch{setIntegrity('Não foi possível concluir a verificação.')}finally{setChecking(false)}}
    return h('section',{className:'dash s25 a307-page a307-settings'},
      h(PageHeader,{kind:'management',title:'Gestão local',description:'Consulte a instalação, a integridade e os registros administrativos.',action:h('button',{className:'btn btn-secondary',onClick:()=>refresh(x=>x+1)},'Atualizar consulta')}),
      h('p',{className:'a307-admin-note'},'Perfil local único, sem autenticação profissional. As ações desta central são apenas consultas.'),
      error?h('p',{role:'alert'},error):!status?h('p',{role:'status'},'Carregando…'):h('div',{className:'a307-grid'},
        h('section',{className:'card s25-item a307-wide'},h('h2',null,'Instalação'),h(Metrics,{className:'a307-data',items:[['Versão instalada',status.versao],['Revisão do banco',status.revisao_banco],['Banco',status.banco],['Agendador interno configurado',status.agendador_configurado?'Ativado':'Desativado']]})),
        h('section',{className:'card s25-item'},h('h2',null,'Integridade do banco'),h('p',null,'A verificação rápida é somente leitura e não comprova integridade clínica ou de todos os campos cifrados.'),h('button',{className:'btn btn-secondary',disabled:checking,onClick:check},checking?'Verificando…':'Verificar integridade'),integrity&&h('p',{role:'status',className:'a307-admin-note'},integrity)),
        h('section',{className:'card s25-item'},h('h2',null,'Registros de backup'),h('p',null,'Até 20 execuções registradas. Não inclui necessariamente as cópias realizadas antes de migrações; não confirma que o arquivo continua disponível.'),status.backups.length?h('ul',null,status.backups.map((b,i)=>h('li',{key:i},date(b.criado_em)+' · '+b.tipo+' · '+(b.sucesso?'Concluído':'Falha')+' · '+(b.integridade_na_criacao?'Integridade verificada na criação':'Sem verificação confirmada')))):h('p',{className:'a307-empty'},'Nenhuma execução registrada.')),
        h(AuditSummary),
        h('section',{className:'card s25-item a307-wide'},h('h2',null,'Privacidade e limites'),h('p',null,'Use dados fictícios. Proteja o banco, a chave e os arquivos exportados. O perfil local não separa profissionais por permissões. A central não oferece download, exclusão ou restauração de backups. Não há separação de contas, papéis administrativos ou auditoria inviolável.'))));
  }
}
