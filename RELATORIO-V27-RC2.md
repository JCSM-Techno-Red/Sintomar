# V27 Insight RC2 — exportação minimizada

Data: 02/12/2026. Candidato local de demonstração.

Exportação do resumo administrativo por PDF e CSV com confirmação explícita e reinício da confirmação ao trocar período. Somente totais: contagens de 1 a 4 mostram intervalo; não há linhas diárias, identificadores, nomes, notas ou conteúdo clínico no arquivo. A barreira é minimização, não anonimização garantida, e não autoriza compartilhar dados reais.

Teste `test_insight_export.py`: confirmação ausente recusada, totais de cinco e uma marcação suprimida, PDF extraído e CSV lido, ausência de dados individuais, cache no-store, download Edge e reinício de confirmação. Evidência PDF/CSV fictícia. Nenhuma alteração do schema, V26 preservada, sem publicação.
