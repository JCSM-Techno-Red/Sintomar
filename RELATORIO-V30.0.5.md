# Sintomar V30.0.5 — Academia e tutorial interativo

Data: 02/12/2026. Desenvolvimento local independente a partir da V30.0.1, sem alterar versões anteriores ou repositório remoto.

## Entregas

- Acesso Tutorial interativo na página inicial, telas internas e guia, no modo normal e demonstração; abre uma nova aba sem interromper a tela em uso.
- 14 módulos, 42 exercícios com tarefas e respostas explicadas, dicas, erros, avanço, revisão e progresso persistido no navegador. Reinício confirmado. Nenhum campo digitado é persistido.
- Bancada prática em todos os módulos, 11 tipos de simulação: modos, tema, cadastro e busca fictícios, organização documental, mapa/declarações ilustrativas, acervos, comparação, estados Sentinel, turno, gráfico/exportação de atividade, manutenção. Estados só em memória.
- Visita guiada opcional às telas reais: realça controles e explica o funcionamento; não clica, pesquisa, grava, exporta ou apaga automaticamente. Controles ausentes no estado atual recebem aviso. Acesso pela Academia ou Acessibilidade. Esc fecha e remove o realce.
- Temas claro, escuro e Clínica, preferências de ampliação e contraste, foco e navegação móvel. Guia de uso incluído.

## Testes executados

| Teste | Resultado |
|---|---|
| Tutorial normal | 42/42 exercícios, erro e dica, persistência/reset, 11 tipos de bancada, ampliação/móvel, visita guiada, sem chamadas `/api/` no simulador e sem alteração dos dados fictícios |
| Tutorial no modo demo | acesso a partir da tela de pacientes, exercício concluído, registros fictícios intactos, duas instalações isoladas |
| Visitas | 11 rotas, 32 controles realçados, 3 estados indisponíveis explicitamente tratados, fechamento e tela móvel |
| Matriz interface | 63 combinações existentes, sem overflow nem erros JS |
| Aceitação Edge | cadastro, CEP simulado, avaliação preexistente, histórico, PDF/PNG, 60 combinações e teclado: aprovado |
| Estabilidade | 7/7 |
| Gestão e controles locais | aprovados |
| Instalação limpa | 78,87 s, reabertura offline 2,57 s, marcador/dependências verificados |
| Cópia V30.0.1→V30.0.5 | 100 cadastros, contexto, medições e PDF preservados; schema 250000000002 mantido; origem intacta, migração legada e chave inválida recusada |

Durante os testes, a bancada de avaliação exigiu rótulo acessível explícito para a seleção do cadastro; corrigido e reexecutado. Todos os testes executados ao final foram aprovados. Nenhum dado real utilizado; nenhum cálculo clínico, regra de diagnóstico ou de prescrição foi adicionado. O tutorial não equivale a formação ou certificação profissional. Diretórios de dados próprios, instalação anterior preservada. Nenhuma publicação.
