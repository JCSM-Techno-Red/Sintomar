/* Sintomar 14: preferences and request feedback; no clinical data is stored here. */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const get = (key, fallback) => { try { return localStorage.getItem(key) ?? fallback; } catch { return fallback; } };
  const set = (key, value) => { try { localStorage.setItem(key, value); } catch {} };
  const nav = $('nav-toggle'), theme = $('theme-toggle'), toolbar = document.querySelector('.redesign-toolbar');
  let collapsed = get('sintomar.nav', 'false') === 'true';
  let mode = get('sintomar.theme', 'light');
  if (!['light','dark','clinic'].includes(mode)) mode='light';
  function apply() {
    document.documentElement.dataset.theme = mode;
    document.body.classList.toggle('nav-collapsed', collapsed);
    if (nav) { nav.setAttribute('aria-expanded', String(!collapsed)); nav.title = collapsed ? 'Expandir menu' : 'Recolher menu'; nav.setAttribute('aria-label', nav.title); }
    if (theme) theme.value = mode;
  }
  nav?.addEventListener('click', () => { collapsed = !collapsed; set('sintomar.nav', String(collapsed)); apply(); });
  theme?.addEventListener('change', () => { mode=theme.value; set('sintomar.theme',mode); apply(); });
  apply();
  if (toolbar && 'ResizeObserver' in window) new ResizeObserver(() => document.documentElement.style.setProperty('--toolbar-height', `${toolbar.offsetHeight}px`)).observe(toolbar);
  const about = $('about-toggle');
  if (about) {
    const dialog = document.createElement('dialog'); dialog.className = 's13-dialog'; dialog.setAttribute('aria-labelledby', 's14-about-title');
    dialog.innerHTML = '<h2 id="s14-about-title">Sintomar 30 · Professional Final (demonstração)</h2><p>Sistema de apoio à avaliação clínica. Não substitui o julgamento profissional.</p><h3>Como utilizar</h3><ol><li>Cadastre ou selecione um paciente.</li><li>Informe os sintomas e regiões corporais; peso e altura são opcionais.</li><li>Abra Registro clínico complementar para caracterizar sintomas selecionados e registrar o contexto.</li><li>Revise os registros de uso de sintomas, rastreabilidade e informações documentais quando disponíveis. Os campos documentais não alteram a pontuação.</li><li>Consulte Documentação e origem dos acervos na biblioteca para distinguir fontes documentais da base de pontuação.</li><li>Na ficha do paciente, use as abas Atendimentos, Medidas, Contexto clínico, Cadastro e Exportação para consultar e comparar os registros.</li><li>Use Relatório de turno para selecionar o período e exportar o resumo em PDF ou CSV.</li><li>Na central de revisão, acompanhe marcações documentais manuais feitas no histórico; não há alertas de urgência automáticos.</li><li>Abra Gestão local para consultar versão, revisão, backups registrados e integridade rápida.</li><li>Consulte Atividade de registros para contagens administrativas por dia.</li></ol><p>Para demonstrações, utilize exclusivamente dados fictícios. Os índices de compatibilidade não são probabilidades diagnósticas.</p><form method="dialog"><button class="s13-close">Fechar</button></form>';
    document.body.append(dialog); about.addEventListener('click', () => dialog.showModal());
  }
  if (!toolbar) return;
  const progress = document.createElement('div'); progress.className = 's14-progress'; progress.hidden = true; progress.setAttribute('aria-hidden', 'true');
  const toasts = document.createElement('div'); toasts.className = 's14-toasts'; toasts.setAttribute('aria-label', 'Notificações');
  document.body.append(progress, toasts);
  let active = 0, timer, lastMessage = '', lastTime = 0;
  function update() {
    progress.hidden = active === 0;
    const status = $('ui-status'); if (status) status.textContent = active ? 'Carregando…' : '';
    document.querySelector('.app-content')?.setAttribute('aria-busy', String(active > 0));
  }
  function notify(message, kind = 'success') {
    if (message === lastMessage && Date.now() - lastTime < 1200) return;
    lastMessage = message; lastTime = Date.now();
    const item = document.createElement('div'); item.className = 's14-toast'; item.dataset.kind = kind; item.setAttribute('role', kind === 'error' ? 'alert' : 'status');
    const text = document.createElement('span'); text.textContent = message;
    const close = document.createElement('button'); close.type = 'button'; close.textContent = '×'; close.setAttribute('aria-label', 'Fechar notificação'); close.addEventListener('click', () => item.remove());
    item.append(text, close); toasts.append(item); while (toasts.children.length > 3) toasts.firstElementChild.remove();
    setTimeout(() => item.remove(), kind === 'error' ? 12000 : 6000);
  }
  function begin() { if (active++ === 0) timer = setTimeout(update, 120); }
  function finish() { active = Math.max(0, active - 1); if (!active) { clearTimeout(timer); update(); } }
  // Observe existing local Axios/XHR requests, without reading payloads or patient identifiers.
  const requests = new WeakMap(), open = XMLHttpRequest.prototype.open, send = XMLHttpRequest.prototype.send;
  XMLHttpRequest.prototype.open = function(method, url, ...rest) {
    const result = open.call(this, method, url, ...rest);
    try { const target = new URL(url, location.href); requests.set(this, target.origin === location.origin && target.pathname.startsWith('/api/') ? {method:String(method).toUpperCase(), pdf:/pdf/i.test(target.pathname), exportacao:target.pathname==='/api/turno/exportar'?target.searchParams.get('formato'):null, suggestion:target.pathname.endsWith('/sugestoes-mapa')} : null); } catch { requests.set(this, null); }
    return result;
  };
  XMLHttpRequest.prototype.send = function(...args) {
    const request = requests.get(this); if (!request) return send.apply(this, args);
    begin(); let done = false, aborted = false;
    const onAbort = () => { aborted = true; };
    const onEnd = () => {
      if (done) return; done = true; this.removeEventListener('abort', onAbort); this.removeEventListener('loadend', onEnd); finish();
      if (aborted) return;
      if (this.status >= 400 || this.status === 0) notify('Não foi possível concluir a solicitação. Revise o aviso da tela e tente novamente.', 'error');
      else if (this.status >= 200 && this.status < 300) {
        if (!request.suggestion && ['POST','PUT','PATCH','DELETE'].includes(request.method)) notify('Solicitação concluída com sucesso.');
        else if (request.pdf) notify('Relatório PDF gerado.');
        else if (request.exportacao === 'pdf' || request.exportacao === 'csv') notify('Relatório de turno gerado.');
      }
    };
    this.addEventListener('abort', onAbort); this.addEventListener('loadend', onEnd);
    try { return send.apply(this, args); } catch (error) { onEnd(); throw error; }
  };
  const root = $('root');
  if (root) {
    const enhance = () => {
      for (const input of root.querySelectorAll('input[placeholder]')) if (!input.getAttribute('aria-label') && !input.labels?.length) input.setAttribute('aria-label', input.placeholder);
    };
    new MutationObserver(enhance).observe(root, {childList:true,subtree:true}); enhance();
  }
})();
