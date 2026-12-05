# V25 Sentinel RC3 — paginação e consistência

Data: 02/12/2026. Candidato de demonstração local.

A RC3 mantém a revisão manual e a trilha RC2, sem nova migração. O histórico passou a ter paginação de 20 eventos, com navegação para anteriores e recentes e opção de repetir consulta em falha. O filtro por turno declara que o estado é o atual, não o estado daquela ocasião. A API anterior mantém o limite padrão de 100 e aceita cursor `antes_de` para acessar eventos anteriores. Não há mudança nas avaliações ou inferências clínicas.

Teste sintético `test_review_pages.py`: 43 eventos em 3 páginas (20, 20, 3), correspondência exata com histórico completo, sem duplicação, limites inválidos rejeitados, navegação no Edge e sem erros JavaScript. Evidência visual anexada. RC1 e RC2 preservadas, sem publicação.
