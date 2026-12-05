/* UI preferences and static navigation only: never reads clinical records. */
(() => {
  const root=document.documentElement;
  const read=(k,d)=>{try{return localStorage.getItem(k)??d}catch{return d}};
  const save=(k,v)=>{try{localStorage.setItem(k,v)}catch{}};
  const sizes=['normal','large','extra'];
  let size=read('sintomar.textSize','normal');if(!sizes.includes(size))size='normal';
  let contrast=read('sintomar.highContrast','false')==='true';
  const apply=()=>{root.dataset.textSize=size;root.dataset.highContrast=String(contrast)};apply();
  const bar=document.querySelector('.toolbar-right')||document.querySelector('.landing .top nav');if(!bar)return;
  const skip=document.createElement('a');skip.className='x28-skip';skip.href='#conteudo-principal';skip.textContent='Ir ao conteúdo principal';
  skip.addEventListener('click',e=>{const main=document.querySelector('main');if(!main)return;e.preventDefault();main.id='conteudo-principal';main.tabIndex=-1;main.focus();main.scrollIntoView({block:'start'})});document.body.prepend(skip);
  fetch('/modo-demo',{cache:'no-store'}).then(r=>r.json()).then(r=>{if(r.demo===true){const banner=document.createElement('div');banner.className='x28-demo';banner.setAttribute('role','status');banner.textContent='DEMONSTRAÇÃO — somente dados fictícios; não use dados reais.';document.body.prepend(banner)}}).catch(()=>{});
  const button=document.createElement('button');button.type='button';button.id='experience-toggle';button.textContent='Acessibilidade';button.title='Preferências e atalhos (Ctrl+Alt+H)';bar.append(button);
  const tutorial=document.createElement('a');tutorial.id='tutorial-toggle';tutorial.className='x28-tutorial';tutorial.href='/tutorial.html';tutorial.target='_blank';tutorial.rel='noopener noreferrer';tutorial.textContent='Tutorial interativo';tutorial.title='Abrir Academia Sintomar em outra aba, sem alterar os registros';bar.append(tutorial);
  const dialog=document.createElement('dialog');dialog.className='s13-dialog x28-dialog';dialog.setAttribute('aria-labelledby','x28-title');
  dialog.innerHTML='<h2 id="x28-title">Acessibilidade e atalhos</h2><p>Preferências visuais salvas apenas neste navegador.</p><label for="x28-size">Tamanho da interface</label><select id="x28-size"><option value="normal">Normal</option><option value="large">Maior (+10%)</option><option value="extra">Ampliado (+20%)</option></select><label class="x28-check"><input id="x28-contrast" type="checkbox"> Reforçar contraste e contornos</label><button type="button" id="x28-reset">Restaurar preferências</button><h3>Localizar área do sistema</h3><p>Busca somente pelos nomes das áreas; não consulta pacientes.</p><label for="x28-search">Buscar área</label><input type="search" id="x28-search" placeholder="Ex.: histórico"><p id="x28-count" role="status"></p><ul id="x28-links"></ul><h3>Tutorial rápido</h3><ol><li>Abra Pacientes e use um cadastro fictício.</li><li>Consulte a área de avaliação para registrar informações de demonstração.</li><li>Abra Histórico e a Central de revisão para consultar o registro.</li><li>Use Gestão local e Atividade de registros para consultar dados operacionais.</li></ol><p>Atalho: Ctrl+Alt+H abre este painel; Esc fecha. Teclado: Tab percorre controles, Enter ativa.</p><form method="dialog"><button class="s13-close">Fechar painel</button></form>';
  document.body.append(dialog);
  const select=dialog.querySelector('#x28-size'),check=dialog.querySelector('#x28-contrast'),search=dialog.querySelector('#x28-search'),list=dialog.querySelector('#x28-links'),count=dialog.querySelector('#x28-count');select.value=size;check.checked=contrast;
  function update(){save('sintomar.textSize',size);save('sintomar.highContrast',String(contrast));apply()}
  select.addEventListener('change',()=>{size=select.value;update()});check.addEventListener('change',()=>{contrast=check.checked;update()});dialog.querySelector('#x28-reset').addEventListener('click',()=>{size='normal';contrast=false;select.value=size;check.checked=false;update()});
  const areas=[['Início','/'],['Avaliação','/?avaliacao=1'],['Pacientes','/pacientes'],['Histórico','/historico'],['Biblioteca','/biblioteca'],['Estatísticas','/estatisticas'],['Relatório de turno','/turno'],['Central de revisão','/sentinel'],['Gestão local','/management'],['Atividade de registros','/insight'],['Guia da demonstração','/guia.html'],['Tutorial interativo','/tutorial.html']];
  const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
  function filter(){const matches=areas.filter(([name])=>norm(name).includes(norm(search.value.trim())));list.replaceChildren(...matches.map(([name,url])=>{const li=document.createElement('li'),link=document.createElement('a');link.href=url;link.textContent=name;li.append(link);return li}));count.textContent=`${matches.length} área(s) encontrada(s).`}
  search.addEventListener('input',filter);filter();
  const tourButton=document.createElement('button');tourButton.type='button';tourButton.textContent='Visita guiada desta tela';dialog.querySelector('h3').before(tourButton);tourButton.addEventListener('click',()=>{dialog.close();import('./tour305.js?v=30.0.7').then(m=>m.startTour())});
  if(new URLSearchParams(location.search).get('tutorial')==='1')import('./tour305.js?v=30.0.7').then(m=>m.startTour());
  function open(){if(dialog.open)return;dialog.showModal();search.focus()}
  button.addEventListener('click',open);dialog.addEventListener('close',()=>button.focus());
  document.addEventListener('keydown',e=>{if(e.ctrlKey&&e.altKey&&!e.shiftKey&&e.key.toLowerCase()==='h'&&!document.querySelector('dialog[open]')){e.preventDefault();open()}});
})();
