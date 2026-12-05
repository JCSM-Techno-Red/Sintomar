# V27 Insight Final

Data: 02/12/2026. Versão local de demonstração.

Entrega: painel administrativo Atividade de registros, contagens de avaliações salvas e marcações criadas em 7/30/90 dias UTC, gráfico paginado de 15 dias com valores textuais e escala comum. PDF e CSV de totais com confirmação; contagens de 1 a 4 são suprimidas e representadas por intervalo. Não inclui identificadores, notas, informações clínicas individuais ou novos cálculos clínicos. O relatório de turno anterior permanece independente. A agregação não garante anonimização.

Validação final: `test_insight.py` aprovou períodos, agregados, zeros, 90 datas distintas em seis páginas e navegação pelo teclado, tema escuro/móvel, sem exceções JavaScript. `test_insight_export.py` aprovou confirmação, PDF/CSV, ausência de dados individuais, supressão e download. `test_management.py` aprovou regressão da central. `test_launcher.py` aprovou fallback de porta e cinco rotas. `test_release.py` confirmou 100 cadastros fictícios copiados de V26 final, medidas, contexto, PDF, schema `250000000002` mantido, hashes originais intactos; migração legada com backup íntegro e chaves ausentes/incorretas/ inválidas recusadas.

Nenhuma instalação real alterada, nenhum dado real, publicação ou alteração de repositório remoto. Diretório padrão independente `%LOCALAPPDATA%\Sintomar-27-Insight-Final`. Todos os testes executados aprovados. Próxima versão: V28 Experience, avaliação da interface e experiência de demonstração.
