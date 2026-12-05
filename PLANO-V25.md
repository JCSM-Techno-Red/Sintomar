# Transição V24 → V25 — Sentinel

Objetivo: organizar pendências documentais e revisão humana em uma central de alertas, preservando a V24 e todas as avaliações existentes. A edição continua local de demonstração; sem dados reais, publicação automática, triagem autônoma, regras de prescrição ou inferência de urgência clínica.

## Inventário inicial e delimitação

| Backlog V25 | Referência existente | Próxima avaliação |
|---|---|---|
| Central de alertas | Relatórios de turno e pendências existem; não foi confirmada central específica | Mapear avisos de interface, registro de pendências, filtros e histórico antes de criar novo componente. |
| Alergias | Declarações históricas de cada avaliação já aparecem na ficha | Exibição documental e origem; não inferir alergia atual ou contraindicação a partir de texto livre. |
| Possíveis interações | Biblioteca farmacológica é informativa | Revisão profissional e fonte verificável necessárias; não gerar pares ou alertas clínicos automáticos sem validação. |
| Contraindicações | Não confirmadas como mecanismo validado | Manter fora da automação clínica até especificação, fonte e aprovação profissional. |
| Registros incompletos | Resumo de preenchimento V24 existe | Diferenciar pendência administrativa de campo opcional; não inferir risco clínico. |
| Medições para revisão | Medidas e contexto já armazenados | Possibilidade de marcar manualmente um registro para revisão, sem limiares, interpretação ou recomendação automática. |
| Relevância dos alertas | A definir | Rótulos administrativos e estado criado/revisado/resolvido; não estimar gravidade, prioridade assistencial ou urgência. |
| Registro de visualização | Auditoria de operações existente | Verificar requisitos de trilha e ações manuais, sem registrar dados sensíveis adicionais desnecessários. |
| Permissões | Perfil local único e edição sem login | Explicitar limitação; não alegar autorização profissional. Planejar acesso real em versão apropriada. |
| Validação de fontes e regras | Roteiro V24 pendente | Revisão independente, evidência e aprovação explícita antes de qualquer uso assistencial. |

## Ordem sugerida

1. Criar cópia `Sintomar-25-Sentinel` e diretório de dados exclusivo; preservar a V24 final.
2. Auditar avisos e pendências existentes, registrar lacunas e testar a baseline fictícia.
3. Implementar central documental somente para registros marcados manualmente e pendências administrativas verificáveis; estado, data, origem e acesso à informação registrada. Não automatizar alertas clínicos.
4. Verificar interação com ficha, histórico, turnos e auditoria; não duplicar registros nem sobrescrever avaliações históricas. Documentar o que depende de validação profissional e controle de acesso.
5. Executar regressão com dados exclusivamente sintéticos, testar migrações em cópias isoladas quando houver, exportar pacote independente e relatório.

V25 não substitui avaliação clínica profissional ou validação de fontes. Qualquer lógica clínica futura exige definição externa, revisão humana, testes independentes e aprovação antes de uso real.
