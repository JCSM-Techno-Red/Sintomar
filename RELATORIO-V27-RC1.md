# V27 Insight RC1 — atividade de registros

Data: 02/12/2026. Candidato local de demonstração.

O relatório de turno da V26 já oferecia contagens agregadas e PDF/CSV. A RC1 adiciona o painel administrativo Atividade de registros, com contagens de avaliações salvas e marcações criadas por dia UTC nos últimos 7, 30 ou 90 dias corridos (incluindo hoje parcial). Barras com escala comum e valores em texto. Não inclui sintomas, hipóteses, faixas etárias, nomes ou identificadores; não produz interpretação clínica, risco individual ou indicador epidemiológico. Os relatórios existentes permanecem independentes. Sem nova migração.

Teste `test_insight.py`: períodos, ausência de dados, zeros, contagens coerentes, recorte histórico, limites e ausência de identificadores, Edge, tema escuro e 390px aprovados. Na primeira execução, associação de rótulo de filtro era ambígua; o rótulo acessível explícito corrigiu o teste de navegação, e a repetição passou. Sintaxe dos módulos verificada. Dados somente fictícios, V26 final preservada.

Próximo: RC2, exportação de dados operacionais minimizados e controles de privacidade. O painel é de demonstração; agregação não garante anonimização.
