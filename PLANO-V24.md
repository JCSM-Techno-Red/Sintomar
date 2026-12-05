# Transição V23 → V24 — Intelligence

Objetivo: melhorar a transparência documental do raciocínio e a rastreabilidade do catálogo, sem transformar o índice de compatibilidade em probabilidade clínica. A V23 final permanece referência local de demonstração. Não publicar automaticamente, não usar dados reais e não introduzir recomendações terapêuticas ou decisões assistenciais autônomas.

## Inventário preliminar (V23)

| Backlog V24 | Evidência atual | Lacuna a investigar |
|---|---|---|
| Explicação de hipóteses | `reasoning16.js` mostra pontuação bruta/máxima, critérios e termos presentes | Verificar consistência da explicação com a versão do motor registrada, inclusive avaliações anteriores. |
| Sintomas contribuintes | `engine.explicar_uso`, `analytics21.js` e resposta armazenada | Validar transparência e fidelidade ao cálculo existente, sem reclassificar a história. |
| Sintomas negados | Campo persistido e exibido, com distinção na explicação | Conferir coerência entre lista presente, negada e não registrada. |
| Informações faltantes | Já existe separação entre termos negados e sem informação | Melhorar apresentação e evitar interpretar ausência de registro como ausência de sintomas. |
| Perguntas complementares | Não confirmado como recurso específico | Investigar somente organização de perguntas documentais para revisão humana, sem recomendações de decisão automatizada. |
| Termos equivalentes | `sinonimos19.json`, `conceito()` e mapeamento de interface | Auditar divergências entre código, catálogos e versão registrada, evitando dupla contagem. |
| Fontes rastreáveis | Biblioteca tem fontes; relação do motor com suas fontes ainda precisa inventário | Mapear provenance por ficha e data; não inventar evidências ausentes. |
| Regras de pontuação | Motor 19 usa compatibilidade ponderada e limites existentes | Testar consistência técnica, registrando mudanças propostas separadamente da validação profissional. |
| Casos simulados | Testes V22/V23 verificam persistência e fluxo, não acurácia clínica | Construir casos técnicos fictícios e testes de expectativas de interface/dados. |
| Validação profissional | Não realizada | Necessária revisão independente e aprovação explícita antes de qualquer alegação de desempenho clínico. |

## Ordem de desenvolvimento sugerida

1. Criar a cópia `Sintomar-24-Intelligence`, mantendo V23 final intacta e storage independente.
2. Executar inventário do motor, metadados de origem, catálogo e explicações já disponíveis. Registrar baseline técnico e limites.
3. Consolidar explicações e estados de informação com foco na rastreabilidade do registro. Não recalcular avaliações históricas nem interpretar pontuação como probabilidade.
4. Revisar termos equivalentes e documentação de fontes; qualquer alteração de lógica clínica deverá ser precedida de justificativa, testes e revisão profissional, sem alegar validação automática.
5. Realizar regressão com dados sintéticos, verificação de interface, compatibilidade e segurança; gerar ZIP independente e relatório de limitações.

## Critérios de saída

Resultados documentais reproduzíveis; separação clara de afirmações presentes, negativas e desconhecidas; origem e versão explícitas; sem perda de dados ou regressões; nenhum uso de informações reais; aprovação humana necessária para publicar ou considerar piloto. A V24 não constitui licença nem validação para uso assistencial.
