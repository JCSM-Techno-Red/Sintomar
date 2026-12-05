# Sintomar V24 — Intelligence / encerramento técnico local

Data: 30/11/2026. Candidata local de demonstração, não publicada e não validada para uso clínico.

## Base e preservação

Cópia independente da V23 final, ZIP SHA-256 `2CCC1BC3D38944193D06E867A16349003B58B2FF3F1636F4AC4159C818E98AE6`. Diretório de dados padrão `%LOCALAPPDATA%\Sintomar-24-Intelligence`; instalações anteriores, ZIPs e repositório remoto preservados. Testes com dados fictícios em bancos temporários; nenhum dado de paciente real utilizado.

## Auditoria preliminar do motor

| Item do planejamento V24 | Evidência na V23 | Resultado RC1 |
|---|---|---|
| Explicação de hipóteses e contribuições | `reasoning16.js`, `engine.explicar_uso`, `analytics21.js` já exibem pontos gravados e termos vinculados | Preservados; linguagem explicita pontuação registrada e origem local. |
| Sintomas negados e não informados | Registro e separação já existentes | Novos registros guardam as equivalências usadas para a apresentação; sem nova inferência. |
| Termos equivalentes | Sete equivalências no arquivo JSON e duplicata na interface | Mapeamentos conferidos idênticos; contagens de termos e grupos gravadas. Não houve alteração do vocabulário. |
| Informações faltantes | A interface já separa ausência de registro de negação | Mantida a distinção, sem inferir ausência ou estado atual. |
| Rastreabilidade | Motor registra versão 19 em resultados; não identifica os arquivos de origem por avaliação | Novas avaliações armazenam identificação SHA-256 e formato do registro. |
| Referências científicas | Biblioteca contém referências documentais; a base de pontuação tem 123 fichas e 1.241 termos listados, sem campo explícito de fonte individual nas fichas auditadas | Lacuna registrada; nenhuma correspondência ou referência clínica inventada. A impressão digital não constitui referência científica. |
| Pontuação | Motor 19, ponderação, cache e limites existentes | Código e resultados preservados; sem recalcular avaliações antigas. |
| Perguntas complementares | Recurso específico não confirmado | Pendente, restrito à organização de informação para revisão humana. |
| Casos simulados | Fluxos anteriores testados | Testes técnicos de persistência, equivalências e igualdade de resultados. Não medem acurácia clínica. |
| Validação profissional | Não realizada | Necessária antes de uso real ou alegação de validade clínica. |

O motor (`engine.py`), a base de pontuação (`Sintomas.json`) e as equivalências (`sinonimos19.json`) permanecem byte a byte iguais à V23 final. Nenhuma regra, peso, condição, tratamento, catálogo ou fonte clínica foi criado/alterado. A auditoria não é validação médica do conteúdo.

## Entrega RC1

Nas novas avaliações com sintomas registrados, o resumo de uso dos sintomas guarda metadados adicionais no campo clínico cifrado existente:

- formato documental 24.1 e origem catálogo local;
- versão de motor presente no resultado (ou ausência de resultado versionado);
- SHA-256 dos arquivos locais do motor, catálogo e equivalências capturados na inicialização;
- quantidade de termos registrados e grupos equivalentes, separados entre presentes e negados;
- representação normalizada dos termos estritamente declarados como negados para apresentação consistente com o vocabulário da avaliação.

O painel **Rastreabilidade do registro** aparece na avaliação e no detalhe histórico. Edições anteriores que não guardavam metadados têm aviso explícito de indisponibilidade; não são reclassificadas nem recebem fingerprints atuais. A explicação mostra pontuações já armazenadas, sem cálculo novo. A interface distingue negação de falta de informação e reforça que compatibilidade não é probabilidade. Avaliações exclusivamente de medidas não ganham resumo de sintomas falsamente atribuído. Se um termo registrado não produz resultado, a proveniência não inventa versão de resultado inexistente.

As impressões digitais identificam os arquivos da distribuição local carregados na inicialização (não existe rota de troca dinâmica de catálogo). Não representam assinatura, certificação de qualidade, fonte científica individual ou garantia de acurácia. Não há migração de banco nem mudança no esquema de armazenamento; a nova propriedade é opcional no modelo de resposta, nula nos registros anteriores sem esse dado.

### Arquivos alterados

- `backend/app/proveniencia24.py`: registro documental, sem cálculo ou modificação de pontuação.
- `backend/app/schemas.py` e `backend/app/routers/diagnostico.py`: propriedade opcional e persistência nas novas avaliações.
- `frontend/dist/assets/analytics21.js`, `reasoning16.js`, `clinical15.css`, `index-qtj-zdic.js`, `index.html`: painel e apresentação dos metadados; alteração localizada de props no bundle existente.
- `iniciar.py`, `backend/app/main.py`, `refinement.js`, `README.md`: isolamento e identificação 24.0.0-rc1.
- `tests/test_proveniencia.py` e `tests/test_release.py`: teste de baseline e compatibilidade V23→V24.

## Testes sintéticos

Windows, Python 3.12, Edge headless em ambiente separado. Teste de proveniência gera avaliação na V23, fecha a instância, copia banco/chave para pasta temporária e executa a V24.

| Verificação | Resultado |
|---|---|
| Arquivos do motor, catálogo e equivalências | SHA-256 igual à V23. |
| Equivalências da interface e backend | Sete entradas idênticas. |
| Resultado de mesma entrada sintética | Array de resultados idêntico na V23 e V24; os três grupos de uso de sintomas também iguais. |
| Contagem documental | Dois termos presentes em um grupo e dois negados em um grupo; representação salva e reabertura iguais. |
| Cifra | Campo clínico da avaliação nova permanece cifrado; fingerprint não aparece em texto puro na coluna. |
| Legado | Resultados originais iguais, proveniência nula, aviso visível, banco/chave sintéticos da origem intactos. |
| Medida sem sintomas e termo sem vínculo | Resumo não criado para medida; termo sem vínculo preservado, resultado vazio e versão de resultado não inventada. |
| Navegador | Avaliação atual, histórico novo/legado, painel e explicações em claro/escuro e largura mobile 390 px, sem overflow ou exceções JS. |
| Regressão | Sete grupos backend, onze máscaras/calendário, linha do tempo, contexto, abas da V23, PDF e inicialização aprovados. Fluxo integrado anterior (cadastro, CEP simulado, sintomas, mapa, histórico, PDF/PNG e 60 combinações de telas) passou sem overflow nem exceções JS. |
| Compatibilidade V23→V24 | 100 cadastros sintéticos, medidas, contexto, exportação longitudinal e integridade preservados; migração anterior e backup aprovados. |
| Proteções herdadas | Chave ausente/incorreta/inválida recusada e no-store confirmado. |

Os resultados são técnicos; igualdade entre versões não prova exatidão de diagnóstico ou segurança para atendimento real. A edição continua sem login e sem criptografia integral.

### Reproduzir

No diretório `aplicativo`, após instalar os requisitos e Playwright para testes:

```bat
.venv\Scripts\python.exe -B tests\test_proveniencia.py C:\copia-v23\aplicativo caminho-das-evidencias
.venv\Scripts\python.exe -B tests\test_release.py C:\copia-v23\aplicativo
```

## Próxima etapa

RC2: revisar a origem documental das fichas existentes e explicitar a diferença entre materiais de referência da biblioteca e a base de pontuação. Investigar divergências e informações ausentes, sem preencher fontes fictícias, alterar regras clínicas ou introduzir recomendações terapêuticas. A validação profissional e a aprovação humana antes de publicação continuam obrigatórias.

## Etapa 2 — RC2: inventário documental e registro de preenchimento

Retomada e conclusão em 02/12/2026, a partir de cópia independente da RC1 (SHA-256 `0EF494B3E27AFA9A9A82CF839336ED0DFA644FCA7C76E910255739615BD720BE`). Diretório de dados padrão `%LOCALAPPDATA%\Sintomar-24-Intelligence-RC2` e versão de API `24.0.0-rc2`. Nenhuma instalação anterior ou repositório remoto alterado. Bancos de testes descartáveis e somente dados fictícios.

### Inventário local

Novo painel **Documentação e origem dos acervos**, na Biblioteca, e rota de leitura `/biblioteca/documentacao`. A consulta retorna contagens agregadas, não associa fichas ou referências individuais às hipóteses, nem envia informações a serviços externos.

| Verificação estrutural | Resultado nesta distribuição |
|---|---:|
| Fichas na base de pontuação | 123 |
| Fichas do motor com campo explícito de fonte | 0 |
| Fichas na biblioteca documental | 29 |
| Com fonte preenchida | 29 |
| Com URL em formato reconhecido | 29 |
| Com origem preenchida | 29 |
| Com data declarada | 29 |
| Com os três metadados estruturais | 29 |

Datas de consulta declaradas pelas fichas: 08/11/2026. Não foram verificadas externamente. Não foi estabelecido vínculo entre as fontes existentes e regras de pontuação. A ausência do campo explícito no motor não prova inexistência histórica de fontes; identifica uma lacuna de documentação. Nenhuma fonte, associação clínica ou conteúdo do motor foi inventado ou criado nesta etapa. O motor, catálogo e equivalências permanecem idênticos à RC1, conforme hashes conferidos.

### Informações documentais registradas

Novas avaliações com sintomas passam a armazenar um resumo opcional de preenchimento: quantidade de caracterizações, campos de contexto preenchidos (de nove), regiões do mapa e quais categorias de medidas foram registradas. O painel mostra também as categorias de medidas sem registro. Trata-se apenas do estado dos campos, sem interpretação de adequação clínica, prioridade, risco, necessidade de nova coleta ou normalidade. O conteúdo é preservado junto ao registro clínico existente, sem migração de banco e sem alterar a pontuação. A RC1 e registros anteriores não recebem esse resumo retroativamente. As avaliações somente de medidas preservam o comportamento anterior.

### Arquivos alterados

- `backend/app/documentacao24.py`, `schemas.py`, `routers/catalogo.py` e `routers/diagnostico.py`: inventário agregado, resumo de preenchimento e modelos de resposta.
- `frontend/dist/assets/documentation24.js`, `analytics21.js`, `clinical15.css`, `index-qtj-zdic.js` e `index.html`: painéis documentais; integração localizada no bundle da Biblioteca e da avaliação.
- `iniciar.py`, `main.py`, `README.md`, `refinement.js`: identificação e isolamento da RC2.
- `tests/test_documentacao.py` e `tests/test_release.py`: testes de aceitação e compatibilidade.

### Evidências

- Inventário API retornou exatamente os totais e estados acima, com verificação externa e vínculo com o motor falsos.
- Cópia de avaliação RC1: proveniência mantida, resumo documental ausente, sem atribuição retroativa; nova avaliação de mesmos dados produziu resultados iguais e contagens documentais corretas. Reabertura manteve o resumo.
- Navegador: Biblioteca, resumo de avaliação nova e legado, claro/escuro, largura 390 px e ausência de exceções JavaScript aprovados. Capturas disponíveis no pacote de evidências.
- A regressão foi repetida na retomada: sete grupos de backend, inicializador/fallback, rastreabilidade RC1 e fluxo de navegador (cadastro, CEP, avaliação, histórico, biblioteca e PDF/CSV) aprovados. Cópia RC1 → RC2 com 100 cadastros, medição, contexto, PDF e banco íntegro aprovada; migração anterior simulada, backup, chave recusada nos casos inválidos e no-store confirmados.

Reprodução, com o ambiente de teste Python 3.12 e Playwright já instalados:

```bat
.venv\Scripts\python.exe -B tests\test_documentacao.py C:\copia-rc1\aplicativo caminho-das-evidencias
.venv\Scripts\python.exe -B tests\test_release.py C:\copia-rc1\aplicativo
```

### Próxima etapa

RC3: consolidar documentação técnica e testes de coerência das explicações, identificar pendências de revisão humana e verificar regressão. Manter o cálculo existente; não gerar recomendações, fontes clínicas não confirmadas ou alegações de acurácia. A revisão profissional permanece uma dependência externa para qualquer alegação de validação clínica.

## Etapa 3 — RC3: coerência da apresentação e roteiro de revisão

Data: 02/12/2026. Cópia independente da RC2 (SHA-256 `8B52816762FD2C204B830C9BE61FDB94EC2481055A8C839E27EFB1079BE679FB`), diretório padrão `%LOCALAPPDATA%\Sintomar-24-Intelligence-RC3`, API 24.0.0-rc3. Instalações e ZIPs anteriores preservados. Testes somente com dados fictícios e instâncias temporárias.

### Consolidação

- A explicação agora indica explicitamente quando sua apresentação usa equivalências armazenadas na avaliação e quando é uma visualização legada. Registros anteriores à proveniência não recebem dados retroativamente.
- O texto de estado vazio diz que não há itens na lista gravada, evitando sugerir que todo o contexto clínico esteja registrado.
- A separação entre a lista gravada de termos faltantes e os negados usa a mesma regra de apresentação existente, isolada em função pura e testável. A normalização de texto do frontend agora também remove espaços externos, alinhando-se à regra de equivalências existente no backend.
- A comparação mantém as listas de termos gravadas e protege a seleção quando o comprimento muda, evitando índices inválidos e resetando para dois itens válidos quando necessário. Nenhuma alteração de pontuação ou inferência.
- Criado `REVISAO-DOCUMENTAL-V24.md`, com pendências e modelo de revisão humana, sem prescrever procedimentos clínicos e sem inventar fontes. A revisão profissional não foi realizada pelo software ou pelos testes.

### Testes

| Item | Resultado |
|---|---|
| Testes unitários de apresentação | 12 asserções sintéticas: origem persistida, legado compatível/literal, listas vazias, seleção válida, lista reduzida, índices duplicados/fora do intervalo e lista sem par. |
| Browser | Avaliação nova/histórico legado, indicação de origem, painel de comparação, telas claro/escuro e mobile sem exceções. |
| Preservação | Motor, catálogo e equivalências idênticos à V23; mesma entrada fictícia retorna array de resultados igual à V23; metadados persistidos e cifrados. |
| Documentação RC2 | Inventário agregado, resumo de preenchimento e registro legado mantidos; nenhuma fonte atribuída indevidamente. |
| Regressão | Sete grupos de estabilidade, inicialização/fallback e fluxo integrado (cadastro, CEP simulado, avaliação, mapa, histórico, PDFs/PNG, 60 combinações de telas, teclado) aprovados sem overflow ou exceções. Cópia RC2 → RC3 de 100 cadastros, medidas/contexto, PDF longitudinal e integridade aprovada; migração simulada, backup e proteções de chave/no-store confirmados. |

O primeiro teste de captura encontrou um seletor de teste ambíguo (a classe também abrangia o painel da RC2). O seletor foi delimitado e a suíte passou; não era falha da aplicação.

### Reprodução

```bat
node tests\test_explanation.mjs
.venv\Scripts\python.exe -B tests\test_proveniencia.py C:\copia-v23\aplicativo caminho-das-evidencias
.venv\Scripts\python.exe -B tests\test_documentacao.py C:\copia-v24-rc1\aplicativo
.venv\Scripts\python.exe -B tests\test_release.py C:\copia-v24-rc2\aplicativo
```

### Próxima etapa

Aceitação final da V24 no escopo documental: instalação limpa, regressão integrada e consistência de registros/explicações. Continuam pendentes a identificação de fontes individuais do motor, revisão profissional independente e avaliação de segurança/regulatória para qualquer uso real. Não haverá publicação automática nem declaração de acurácia clínica.

## Etapa 4 — aceitação final e transição para V25

Data: 02/12/2026. Cópia independente da RC3, ZIP de referência SHA-256 `FD2945837CEBC80B69D48919C972371A79266F5D051C8B361DE94FAE12F4B38B`. Identificação local `24.0.0`; pasta padrão `%LOCALAPPDATA%\Sintomar-24-Intelligence-Final`, separada de candidatas e versões anteriores. Nenhuma alteração no repositório remoto ou em instalações em execução. Não houve mudança de motor, catálogo, equivalências, pesos, tratamento, conteúdo clínico ou schema nesta etapa.

### Aceitação final

| Verificação | Resultado |
|---|---|
| Motor, catálogo e equivalências | Hashes iguais à V23 final; entradas fictícias comparadas produziram arrays de resultados iguais. |
| Proveniência e resumo documental | Persistência, reabertura e registros históricos sem atribuição retroativa aprovados. |
| Comparação e listas gravadas | 12 asserções sintéticas de apresentação aprovadas; ausência de itens, origem legada, seleção reduzida. |
| Avaliação e biblioteca | 24 combinações de duas telas, três temas e quatro resoluções (1920×1080, 1366×768, 1093×614, 390×844); 36 expansões por teclado; sem overflow ou exceções JS; registro original inalterado. |
| Instalação limpa | `Abrir-Sintomar.cmd` em cópia descartável com espaços no caminho: 49,26 s; reabertura sem índice pip: 9,58 s; saúde do servidor aprovada. |
| Compatibilidade RC3→V24 final | 100 cadastros fictícios, medição, contexto e PDF longitudinal preservados; hash original e chave intactos, integridade SQLite OK. |
| Migração e proteções | Revisão anterior simulada, backup íntegro, chave ausente/incorreta/inválida recusada, no-store confirmado. |
| Regressão integrada | Sete grupos backend, onze máscaras, cadastro, CEP simulado, avaliação, mapa, histórico, PDF/PNG, 60 combinações de telas anteriores e navegação por teclado aprovados; linha do tempo, contexto, cinco abas, exportação longitudinal e fallback também passaram. |
| Dependências | `pip-audit`: nenhum aviso conhecido retornado na consulta; `pip check`: sem requisitos quebrados. Não é certificação de segurança. |

Novo teste de interface `test_documentation_matrix.py` incluído na distribuição. Evidências em ZIP independente. Testes foram realizados no Windows, Python 3.12, Node e Edge; dados e bancos exclusivamente sintéticos. Essa aceitação não mede acurácia clínica nem equivale a auditoria formal de acessibilidade.

```bat
.venv\Scripts\python.exe -B tests\test_documentation_matrix.py caminho-das-evidencias
.venv\Scripts\python.exe -B tests\test_clean_install.py
node tests\test_explanation.mjs
```

### Encerramento do escopo

A V24 está encerrada como referência local de demonstração **no escopo técnico-documental**. Itens clínicos do planejamento original não foram considerados concluídos: identificação individual de fontes de regras, revisão e aprovação profissional, avaliação independente de acurácia e segurança clínica, e eventuais perguntas complementares de natureza clínica permanecem pendentes. Não foi criada recomendação terapêutica, interpretação automatizada de risco ou validação clínica. O roteiro em `REVISAO-DOCUMENTAL-V24.md` registra dependências humanas. A V25 deve começar em cópia independente, com foco inicial em pendências documentais; planejamento em `PLANO-V25.md`.
