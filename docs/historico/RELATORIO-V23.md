# Sintomar V23 — Continuity / encerramento técnico local

Data: 30/11/2026. Primeiro pacote candidato local de demonstração. Sem publicação ou validação clínica.

## Base e preservação

A V23 partiu de uma cópia independente da V22 final (`Sintomar-22-Stability-Final.zip`, SHA-256 `2ADFA10F2D1B09708BCF5EC064D70157E87A08ED86967E91B98AC2679643D84A`). O diretório padrão de dados agora é `%LOCALAPPDATA%\Sintomar-23-Continuity`, separado da V22 e V21. Não houve alteração no repositório remoto ou na V22 original. A documentação histórica da V22 acompanha esta cópia em `RELATORIO-V22.md`.

## Auditoria do backlog — antes de implementar

| Item V23 | Situação na V22 | Entrega RC1 |
|---|---|---|
| Linha do tempo dos atendimentos | Histórico individual existente; sem visão longitudinal paginada com período e sintomas na ficha | Nova visão na ficha, integrada aos registros reais existentes. |
| Evolução de medidas clínicas | Antropometria, temperatura e glicemia já exibidas, com links de origem | Preservadas, também disponíveis na comparação. |
| Comparação entre avaliações | Comparação de hipóteses dentro do mesmo atendimento; variação antropométrica | Comparação de duas avaliações salvas, com registros lado a lado. |
| Sintomas recorrentes | Sintomas presentes e negados persistidos; sem totalizações longitudinais na ficha | Contagem de termos presentes em duas ou mais avaliações, com negados em coluna independente. |
| Alergias | Campo por avaliação | Não duplicado; histórico longitudinal separado a avaliar na RC2. |
| Medicamentos informados | Campo por avaliação | Idem. |
| Antecedentes pessoais/familiares | Contexto por avaliação | Idem. |
| Anotações profissionais | Contexto e observação já existem | Organização longitudinal a avaliar na RC2. |
| Ficha em abas | Ficha com seções, cadastro em etapas | A avaliar após consolidação das informações. |
| Exportação da ficha | PDF individual já existente e aprovado na V22 | Preservado; revisão de conteúdo longitudinal e autorização permanece pendente. |

## Novidades RC1

- Linha do tempo com registros mais recentes primeiro, filtro por data inicial e final, paginação de 20 itens, sintomas presentes/negados e links para abrir a avaliação original. Não cria duplicatas de registros.
- Comparação de duas avaliações selecionadas na ordem escolhida, mostrando peso, altura, IMC, temperatura, glicemia, contexto/tipo/horário da medição, sintomas presentes/negados e quantidade de regiões marcadas. Campo ausente não significa normalidade ou ausência de sintoma. Não calcula mudança de diagnóstico ou risco, nem trata glicemias de contextos diferentes como equivalentes.
- Recorrências por nome registrado, contadas no máximo uma vez por avaliação, com separação expressa entre presença e negação. A lista inclui termos presentes em pelo menos duas avaliações. Janela explícita de até 500 avaliações recentes do período; sem agrupamento automático de sinônimos ou inferência de ausência quando não há registro.
- Estado vazio, carregamento, erro de consulta, período inválido, seleção limitada a duas avaliações, navegação e adaptação visual aos temas e telas testadas. Reutiliza estilos e componentes da V22.
- A API busca apenas avaliações do paciente selecionado, preserva auditoria e não altera registros históricos. Não houve migração de schema nem alteração de motor, catálogo, regras de pontuação, PDF ou cálculo de medidas.

## Mudanças de arquivos

| Arquivo | Alteração |
|---|---|
| `backend/app/schemas.py`, `backend/app/routers/diagnostico.py` | Novos formatos e rotas somente de leitura, paginação, recorte temporal, recorrências e comparação. |
| `frontend/dist/assets/continuity23.js`, `analytics21.js`, `clinical15.css`, `index.html` | Componente modular integrado à ficha, filtros e comparação; estilos responsivos e cache de recursos atualizado. |
| `iniciar.py`, `backend/app/main.py`, `refinement.js`, `README.md` | Isolamento de dados e identificação 23.0.0-rc1. |
| `tests/test_continuity.py`, `tests/test_release.py` | Aceitação de API/navegador e atualização do teste de compatibilidade V22→V23. |

## Testes sintéticos executados

Windows, Python 3.12, ambiente virtual com os mesmos requisitos da V22, Microsoft Edge via Playwright. Bancos temporários sem dados reais. A V22 foi executada como baseline para gerar a cópia fictícia.

| Verificação | Resultado |
|---|---|
| Linha do tempo vazia e paciente com 3 avaliações | OK |
| Ordenação, data futura, período invertido e limpar filtros | OK |
| Recorrência | Termo ficticiamente presente em 2 avaliações e negado em 1; resultado exato. |
| Comparação | Duas avaliações com glicemias Jejum/Casual, medidas diferentes e ausentes; resultados iguais ao registro de origem. |
| Validação da comparação | Mesma avaliação recusada; registro inexistente recusado. |
| Histórico imutável | Conteúdo do registro original igual antes/depois das consultas. |
| Paginação | 22 avaliações recuperadas em páginas de 20 e 2, sem duplicidade. |
| Interface | Comparação, filtros, estado vazio, temas claro/escuro e largura 390/1366, sem exceções JS. |
| Backend legado | 7 grupos de regressão, incluindo backup, recuperação e validações aprovados. |
| Fluxo de navegador herdado | Cadastro, temas, CEP offline, medidas, histórico, biblioteca e PDF/CSV aprovados. Primeiro teste sem captura mediu contraste durante transição CSS; teste corrigido para esperar a transição e repetido com resultado 11,92:1, sem alterações de estilo para esse caso. |
| Máscaras / inicialização | 11 asserções JS, rota de saúde e fallback de porta já verificados. |
| Compatibilidade V22 → V23 | 100 cadastros, avaliação e campos cifrados preservados em cópia; integridade SQLite OK; hash do banco sintético original e chave inalterados. |
| Migração anterior simulada | Revisão 150000000001 → 200000000001 e backup pré-migração aprovados. |
| Proteções herdadas | Chave ausente/incorreta/inválida recusada, Cache-Control no-store confirmado. |

As medidas comparativas locais das rotas antigas com 100 pacientes não indicaram regressão material (mediana de listagem V22 62,3 ms, V23 62,0 ms). A nova consulta é delimitada a 50 itens por página (interface usa 20) e recorrências em até 500 registros. Teste dedicado de volume longitudinal e acessibilidade formal permanecem abertos.

### Reprodução

No diretório `aplicativo`, após instalar requisitos e Playwright para testes:

```bat
.venv\Scripts\python.exe -B tests\test_continuity.py caminho-das-evidencias
.venv\Scripts\python.exe -B tests\test_release.py C:\copia-v22\aplicativo
```

## Próximos passos

1. RC2: revisar histórico de alergias, medicamentos informados, antecedentes e anotações profissionais, preservando a data e a origem de cada declaração. Distinguir informação de uma avaliação de um estado atual confirmado pelo profissional; não preencher histórico automaticamente com inferências.
2. RC3: organizar ficha e abas, revisar exportação longitudinal sem alterar registros ou introduzir prescrição; validar a integração com as ferramentas existentes.
3. Aceitação final V23: regressão, acessibilidade, desempenho longitudinal, compatibilidade, documentação e aprovação humana, sem publicação automática.

Esta edição continua local sem login e com criptografia seletiva; não é apropriada para dados reais ou decisões assistenciais. Nenhuma alegação de validação clínica, segurança integral ou LGPD.

## Etapa 2 — RC2: histórico do contexto clínico

### Preservação da instalação anterior

A RC2 foi desenvolvida a partir de cópia independente `Sintomar-23-Continuity-RC2` da RC1. O ZIP RC1 permanece com SHA-256 `A613ED9CF29D2D3F558E407DE0607DCF1005F9FBF6538B9FFA4E036F22062099`. A pasta padrão da RC2 é `%LOCALAPPDATA%\Sintomar-23-Continuity-RC2`, diferente do caminho da RC1. A RC1 que o autor informou estar aberta não foi acessada, interrompida ou atualizada; os testes executaram instâncias e bancos temporários próprios, com fallback de porta quando necessário. Não houve acesso a dados da instalação real nem publicação.

### Novidades e limites

O contexto já era registrado na avaliação. Em vez de criar outro cadastro ou migrar automaticamente declarações antigas para um estado atual, a RC2 passa a exibi-las na ficha em um histórico documental, com texto preservado, categoria, data/hora da avaliação e link para o registro de origem. O resultado é somente leitura; novos registros continuam sendo preenchidos no fluxo de avaliação existente.

| Categoria | Informações preservadas |
|---|---|
| Alergias | Declarações relatadas na avaliação, inclusive negações expressas em texto. |
| Medicamentos informados | Texto registrado no atendimento, sem prescrição, reconciliação ou inferência de uso atual. |
| Antecedentes | Condições preexistentes, histórico familiar, cirurgias e lesões. |
| Exposições e hábitos | Informações opcionais relatadas. |
| Anotações profissionais | Observações registradas pelo profissional naquela avaliação, sem sobrescrever observações anteriores. |

Filtros independentes por categoria e período; ordenação decrescente, paginação de 20 registros por página (API permite até 50), janela explícita de até 500 avaliações recentes do período. O resultado informa quantidade avaliada e total do período; registros mais antigos podem ser consultados recortando o período. Campos vazios não geram declarações negativas; registros contraditórios permanecem separados. Não foi criada lista de alergias/medicamentos atuais confirmados nem mecanismo de inferência clínica. Não houve migração de schema; as declarações permanecem no campo clínico cifrado existente. A edição continua sem autenticação profissional.

### Arquivos alterados

- `backend/app/schemas.py` e `backend/app/routers/diagnostico.py`: formato e consulta somente leitura com categoria, período, origem, texto e paginação; auditoria sem copiar as declarações para o detalhe do log.
- `frontend/dist/assets/context-history23.js`, `analytics21.js`, `clinical15.css` e `index.html`: componente na ficha, categorias, filtros, estados e layout responsivo.
- `iniciar.py`, `backend/app/main.py`, `refinement.js` e `README.md`: versão 23.0.0-rc2, pasta de dados independente, instruções de segurança.
- `tests/test_context_history.py` e `tests/test_release.py`: novos testes e compatibilidade RC1→RC2; testes RC1 preservados.

### Evidências de testes

Windows, Python 3.12, Edge headless, bancos descartáveis com dados exclusivamente fictícios.

| Verificação | Resultado |
|---|---|
| Histórico dos nove campos | Texto declarado idêntico ao do registro de origem; ordenação e agrupamento por avaliação corretos. |
| Alergias com declarações sucessivas diferentes | Ambas exibidas com suas datas, sem substituir nem inferir estado atual. |
| Medicações, antecedentes, exposições, hábitos e anotações | Filtro por categoria aprovado, incluindo observação em duas linhas. |
| Ausência e recorte | Campo em branco não listado; período futuro vazio; limites temporais inclusivo/exclusivo aprovados; período invertido e categoria inválida recusados. |
| Isolamento documental | Cadastro fictício separado conserva seu próprio contexto; registro original inalterado. |
| Fluxo do navegador | Registro pela avaliação existente, exibição na ficha, filtros e abertura do atendimento de origem; tema claro/escuro e página de 390 px sem overflow, sem exceções JS. |
| Paginação | 22 avaliações com anotações em páginas de 20 e 2, sem duplicidade. |
| Compatibilidade RC1 → RC2 | 100 pacientes, medição e contexto anterior recuperados na cópia; integridade OK, banco e chave sintéticos de origem com hashes inalterados. |
| Migração anterior simulada e proteções | Backup pré-migração, revisão 150000000001 → 200000000001, chave inválida/ausente/incorreta recusada e no-store verificado. |
| Regressão | Sete grupos de backend, onze verificações de máscaras, fallback de porta e aceitação de linha do tempo/recorrência/comparação da RC1 aprovados; fluxo do navegador herdado também aprovado (cadastro, CEP, medidas, histórico, biblioteca e PDF/CSV). |

Reprodução (no diretório `aplicativo`, após instalar requisitos + Playwright para testes):

```bat
.venv\Scripts\python.exe -B tests\test_context_history.py caminho-das-evidencias
.venv\Scripts\python.exe -B tests\test_continuity.py
.venv\Scripts\python.exe -B tests\test_release.py C:\copia-rc1\aplicativo
```

### Próxima etapa

RC3: organização da ficha em abas, integração entre a linha do tempo, medidas e contexto, e revisão da exportação individual/longitudinal com explicitação das limitações de autorização local. Aceitação final: desempenho com volume longitudinal, acessibilidade, instalação e regressão completa. Sem publicação automática e sem validação clínica.

## Etapa 3 — RC3: ficha em abas e exportação longitudinal

### Preservação

Cópia independente da RC2, ZIP de referência SHA-256 `26C6339ADDEA645B198E41ABB3432EC5BDF410BD846AE8200638F04EE5465518`. Pasta padrão da RC3 `%LOCALAPPDATA%\Sintomar-23-Continuity-RC3`, separada da RC2 e RC1. Todas as instâncias de teste usaram diretórios temporários; nenhuma instalação real, ZIP anterior ou repositório remoto foi alterado.

### Ficha do paciente

Cinco abas reais, com navegação por clique/teclado (setas, Home, End), foco, aria-selected e associações tab/painel. A seleção/comparação em andamento permanece ao trocar de aba, e os painéis inativos ficam ocultos da navegação acessível.

| Aba | Conteúdo |
|---|---|
| Atendimentos | Linha do tempo, filtros, comparação, recorrências e histórico anterior preservado. |
| Medidas | Históricos de antropometria, temperatura e glicemia existentes. |
| Contexto clínico | Histórico documental e filtros da RC2. |
| Cadastro | Dados pessoais, contato, endereço, emergência e observações existentes. |
| Exportação | PDF longitudinal parametrizado, com confirmação explícita. |

O bundle frontend distribuído não tem fonte React integral; foi feita apenas uma substituição localizada no ponto de composição da ficha, reaproveitando os elementos antigos sem reescrever sua lógica. Componente novo isolado no arquivo `patient-tabs23.js`.

### Exportação

O PDF longitudinal inclui nome do paciente, período, quantidade exportada/total, data UTC e identificador de origem de cada avaliação, sintomas presentes e negados, quantidade de regiões, medidas e informações de glicemia. Não inclui campos de cadastro como CPF, endereço ou telefone. A inclusão das declarações clínicas é opcional e desmarcada por padrão; texto livre escolhido para exportação não é anonimizado automaticamente. O limite selecionável é 10, 25 ou 50 avaliações recentes do período, claramente informado no documento. Campos sem registro permanecem identificados, sem interpretação clínica.

Antes de gerar o novo documento, a interface requer confirmação explícita de intenção. A API recusa a ausência da declaração, valida período e limite, restringe o resultado ao paciente selecionado no perfil local, registra a exportação na auditoria sem copiar as declarações clínicas e devolve `Cache-Control: no-store`. Isso **não representa autenticação, verificação de identidade ou autorização profissional**: a edição local continua sem login. A ficha de cadastro tradicional permanece acessível no cabeçalho, e não ganhou o novo fluxo de confirmação.

O PDF antigo foi revisado para exibir com segurança texto literal, quebrar linhas de campos, identificar hipóteses como não confirmadas, numerar páginas e manter o título do histórico com sua tabela; o relatório longitudinal tem cabeçalho de continuação e rodapé numerado. Nenhuma alteração em schema, algoritmo de compatibilidade, catálogo ou avaliações salvas.

### Arquivos alterados

- `frontend/dist/assets/patient-tabs23.js`, `analytics21.js`, `clinical15.css`, `index-qtj-zdic.js`, `index.html`: composição da ficha, abas e formulário de exportação.
- `backend/app/routers/pacientes.py`, `backend/app/pdf_export.py`: exportação longitudinal e melhorias no PDF da ficha existente.
- `iniciar.py`, `backend/app/main.py`, `refinement.js`, `README.md`: isolamento e versão 23.0.0-rc3.
- `tests/test_patient_workspace.py`: novos testes de interface e PDF; testes RC2 e compatibilidade atualizados para as abas.

### Validação

| Teste | Resultado |
|---|---|
| Cinco abas, seleção, teclado e painel oculto | OK, incluindo preservação de seleção da linha do tempo. |
| Conteúdo de cada aba | OK: dados, medidas, contexto, histórico e exportação presentes. |
| PDF longitudinal | OK: confirmação obrigatória, contexto opcional, filtros, limite, vazio, origem, símbolos literais e ausência de campos cadastrais restritos. |
| Ficha PDF anterior | OK, texto literal preservado e paginação/legibilidade revisadas. |
| Evidência visual | Dois PDFs de 2 páginas cada gerados com dados fictícios, extraídos com pypdf e renderizados com Poppler. Inspeção visual após ajustes sem corte de texto ou cabeçalhos órfãos; aviso ambiental de fontes do renderizador não impediu a renderização. |
| Navegador | Edge em 1366 e 390 px, tema claro/escuro, download confirmado, sem exceções JS. |
| Compatibilidade RC2 → RC3 | 100 pacientes fictícios, medição e contexto preservados, PDF longitudinal gerado a partir de registro existente; banco e chave da origem com hashes intactos e integridade SQLite OK. |
| Regressões | Sete grupos de backend, testes RC1/RC2 de contexto, comparação e paginação, inicializador/fallback, fluxo de cadastro, histórico, biblioteca, relatório PDF/CSV aprovados. |

Reprodução adicional (a partir de `aplicativo`):

```bat
.venv\Scripts\python.exe -m pip install playwright pypdf
.venv\Scripts\python.exe -B tests\test_patient_workspace.py caminho-das-evidencias
.venv\Scripts\python.exe -B tests\test_release.py C:\copia-rc2\aplicativo
```

Playwright e pypdf são ferramentas de teste, não requisitos de execução do aplicativo. Os exemplos de PDF e as capturas usam apenas dados sintéticos e são entregues em arquivo de evidências independente.

### Próxima etapa

Aceitação final da V23 com foco em carga longitudinal, limites de exportação, instalação limpa e acessibilidade básica em todos os temas, regressão integrada e consolidação da documentação. A V23 continua candidata de demonstração sem homologação clínica, segurança certificada ou publicação automática.

## Etapa 4 — aceitação final e passagem para V24

### Base e isolamento

Cópia independente da RC3 finalizada em 30/11/2026; ZIP RC3 de origem SHA-256 `FCA188DFF26BA1AD3B486A619F25A3402145D3CF36BE04339749423DBA404FB4`. A versão da API agora é `23.0.0`; a pasta padrão é `%LOCALAPPDATA%\Sintomar-23-Continuity-Final`, separada de RC1, RC2, RC3, V22 e V21. Nenhuma alteração nas instalações existentes ou repositório remoto; testes com bancos temporários fictícios. Nesta etapa não houve alteração do schema, regras clínicas, lógica de pontuação, catálogo ou PDF, apenas identificação final e testes adicionais.

### Aceitação de volume e limites

Em Windows/Python 3.12, um cadastro fictício recebeu 505 avaliações salvas pela API em 9,90 s. A janela recente de 500, total do período, paginação (26 páginas para a linha do tempo com 20 por página), filtro de período e comparação entre uma avaliação antiga e uma recente foram verificados. Os cinco registros mais antigos fora da janela de contexto voltaram a ser acessíveis com recorte temporal. A recorrência devolveu a contagem correta da amostra, sem misturar negações ou registros fora do período.

PDF longitudinal de 50 avaliações gerou 13 páginas. A extração confirmou todos os 50 IDs esperados, nenhum ID fora do limite, abrangência `50 de 505`, e recuperação de cinco avaliações antigas no recorte correto. Pedido de 51 avaliações foi recusado. A verificação foi técnica, sem examinar ou interpretar conteúdo clínico real.

36 consultas locais, até quatro simultâneas, concluídas sem falha:

| Rota longitudinal | Mediana | Máximo |
|---|---:|---:|
| Linha do tempo | 207,0 ms | 439,3 ms |
| Contexto | 109,9 ms | 236,5 ms |
| Comparação | 86,5 ms | 143,0 ms |

Resultados exploratórios do ambiente de teste, não certificação de carga de produção. Não há evidência de gargalo que justifique alterar o motor nesta etapa.

### Aceitação de interface

60 combinações de cinco abas, três temas e quatro resoluções (1920×1080, 1366×768, 1093×614 e 390×844) aprovadas, com apenas um painel ativo na árvore de acessibilidade, sem overflow horizontal ou exceções não tratadas. Contraste calculado mínimo do texto da aba ativa: 5,13:1. Doze verificações de navegação por teclado (Home/End) e foco visível passaram. Não substitui uma auditoria formal integral de acessibilidade.

### Instalação e compatibilidade

- `Abrir-Sintomar.cmd` em cópia descartável com caminho contendo espaços, instalação limpa 53,53 s, reabertura sem índice pip 4,12 s; saúde do servidor aprovada.
- Cópia RC3 → V23 final: 100 cadastros sintéticos, medição e contexto recuperados; PDF longitudinal gerado de registro anterior. Hash do banco/chave sintéticos de origem inalterado, integridade SQLite aprovada. Revisão de schema permanece `200000000001`.
- Migração anterior `150000000001 → 200000000001` e backup pré-migração íntegro novamente verificados. Abertura com chave ausente, incorreta ou inválida recusada; no-store confirmado.

### Regressão e fechamento

Sete grupos de backend, onze verificações de máscaras, inicialização/fallback, testes RC1 de linha do tempo/recorrência/comparação, RC2 de histórico do contexto, RC3 de abas/exportação e compatibilidade final aprovados. Regressão integrada de cadastro, CEP simulado, sintomas, mapa, contexto, histórico, PDFs/PNG e 60 combinações anteriores de telas também passou sem overflow ou exceções JS. `pip-audit` retornou `No known vulnerabilities found` nas dependências declaradas e `pip check` retornou `No broken requirements found`, na consulta desta data; não equivale a certificação de segurança. Novos testes `test_longitudinal_limits.py` e `test_workspace_matrix.py` adicionados à distribuição. Os testes de PDF continuam dependentes de pypdf somente no ambiente de teste; execução normal não exige Playwright ou pypdf.

```bat
.venv\Scripts\python.exe -B tests\test_longitudinal_limits.py
.venv\Scripts\python.exe -B tests\test_workspace_matrix.py caminho-das-evidencias
.venv\Scripts\python.exe -B tests\test_clean_install.py
```

Os objetivos documentais da V23 foram entregues e testados nos cenários descritos. Encerramento técnico local de desenvolvimento autorizado, sem publicação automática ou homologação clínica. A confirmação de exportação não equivale à autenticação profissional; a edição segue sem login e sem criptografia integral do banco. Dados reais e decisões assistenciais continuam fora deste aceite. V24 deve iniciar de cópia independente; inventário e roteiro em `PLANO-V24.md`.
