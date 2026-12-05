# Revisão defensiva — V30

Escopo: código local, ambiente Windows de demonstração, dados exclusivamente fictícios. Sem testes de intrusão, sem avaliação de sistemas externos, sem certificação de segurança.

## Controles e evidência

- Servidor vinculado ao loopback, host local aceito; restrição de origem nas gravações HTTP do navegador quando `Origin` está presente. Não é autenticação nem autorização de um profissional.
- Respostas com `nosniff`, política sem referência, bloqueio de enquadramento, restrições de base e objetos; APIs e indicador demo sem cache. A política de conteúdo é parcial, não uma CSP integral.
- Campos sensíveis selecionados cifrados; chave separada. Nomes, metadados e alguns conteúdos permanecem em texto claro. Backups e exportações exigem custódia e proteção do dispositivo.
- Ambiente de instalação isolado; lista fixa de 36 dependências de execução baseada em instalação limpa Windows/Python 3.12, sem hashes de artefatos. Verificação do marcador e `pip check` após instalação.
- Consulta `pip-audit` dos requisitos resolvidos e da lista fixa em 02/12/2026: 36 pacotes em cada consulta, zero vulnerabilidades conhecidas reportadas. Resultado é circunstancial, não garante ausência de vulnerabilidades ou segurança do código/frontend.

## Pendências para uso profissional

Autenticação, autorização por recurso, identidade, proteção integral em repouso, custódia de chaves, segregação de clínicas, política de retenção, gestão de incidentes, avaliação de componentes frontend e revisão independente. O log de auditoria e trilha local não são invioláveis. Não exponha esta edição à rede, não use com pacientes reais nem tome decisões clínicas com ela.
