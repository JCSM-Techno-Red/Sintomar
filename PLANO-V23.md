# Transição V22 → V23 — Continuity

Objetivo: consolidar acompanhamento longitudinal sem duplicar recursos existentes. A V22 permanece referência local de demonstração. Não publicar sem autorização do autor; não usar dados reais em desenvolvimento.

## Inventário preliminar de código V22

| Backlog V23 | Evidência atual | Próxima investigação |
|---|---|---|
| Linha do tempo de atendimentos | Ficha com histórico de diagnósticos e links de avaliação | Verificar integração, ordem, filtros e limites antes de criar nova tela. |
| Evolução de medidas | Antropometria, temperatura e glicemia já possuem histórico na ficha (`clinical15-ui.js`, `analytics21.js`) | Verificar comparações e dados incompletos; preservar algoritmos e unidades. |
| Comparação entre avaliações | Existe comparação de hipóteses e variação antropométrica entre medidas; são conceitos diferentes | Confirmar lacuna na comparação de duas avaliações salvas e projetar somente o necessário. |
| Sintomas recorrentes | Histórico armazena sintomas selecionados e explicitamente negados | Verificar ausência de agregação longitudinal; se necessária, separar registros presentes de negados. |
| Alergias, medicamentos, antecedentes, anotações | Campos opcionais no contexto clínico de cada avaliação | Diferenciar informação pontual de histórico longitudinal; não inferir atualização de ficha sem confirmação profissional. |
| Ficha em abas | Ficha apresenta seções e evolução; cadastro tem etapas | Verificar usabilidade e organização antes de modificar navegação. |
| Exportação da ficha | PDF individual existente e testado | Revisar conteúdo e explicitar limitações de autorização da edição local sem login. |

## Ordem sugerida de desenvolvimento

1. Congelar a V22 e criar cópia independente `Sintomar-23-Continuity`, com armazenamento próprio e testes sintéticos.
2. Executar inventário funcional da ficha. Mapear endpoints, persistência e componentes de acompanhamento existentes; registrar lacunas comprovadas.
3. Propor melhorias incrementais na linha do tempo e comparação de avaliações, mantendo registros históricos imutáveis e sem inferência diagnóstica nova.
4. Avaliar organização longitudinal de informações declaradas (alergias, medicamentos e antecedentes), com fonte, data e indicação de informação não registrada. Não introduzir prescrição, avaliação automática de risco ou recomendação terapêutica nesta versão.
5. Verificar migração e compatibilidade em cópia fictícia da V22; testes de formulário, ficha, exportação, acessibilidade e regressão. Gerar pacote separado e relatório.

Critério de saída: fluxos sintéticos reproduzíveis, preservação de funcionalidades, documentação, segurança e dados históricos, sem publicação automática nem alegação de validação para uso assistencial.
