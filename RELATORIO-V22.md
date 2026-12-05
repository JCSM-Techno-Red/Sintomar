# Sintomar V22 — Stability / encerramento técnico local

Data: 30/11/2026. Estado: candidata local em desenvolvimento, não publicada e não validada para uso clínico.

## Base e preservação

- Anexo original `Sintomar-GitHub(1).zip`, 4.151.430 bytes, SHA-256 `DC337B65CA1A64572D244F38025EF9DEB353B5677DB40327DE71855B21693012`.
- Extração em cópia separada `Sintomar-22-Stability`, sem alterar o ZIP original, a V21 instalada ou o repositório remoto.
- O ZIP original contém backend legível, seis migrações e frontend compilado, mas não contém projeto frontend completo ou suíte de testes. A revisão não equivale a auditoria exaustiva de toda a aplicação.
- Referências: [Backlog V22–V30](https://chatgpt.com/space/page_15e71e69e62c819190bb1094dff0a445) e [Planejamento](https://chatgpt.com/space/page_cbc74fe69eb48191b26e10946c8d7b9e). V23–V30 não implementadas; não houve alteração nessas páginas.

## Mudanças

| Arquivo | Alteração e motivação |
|---|---|
| `backend/app/schemas.py` | Nome obrigatório após remoção de espaços; rejeitar nulo explícito na edição sem impedir atualizações parciais. Validar e normalizar telefone, celular, telefone de emergência e CEP; opcionais continuam opcionais. |
| `backend/app/routers/pacientes.py` | Não gravar termo de busca (que pode conter CPF) no detalhe da auditoria. Mantém indicação de busca e quantidade. |
| `iniciar.py` | Pasta padrão de dados dedicada à V22, preservando a V21. |
| `backend/app/main.py`, `frontend/dist/assets/refinement.js`, `README.md` | Identificação de candidata local e isolamento documentado. |
| `tests/` | Testes sintéticos de regressão, máscaras e inicializador. |

Nenhuma alteração em motor de compatibilidade, catálogo clínico, estrutura/migração de banco, regras de IMC, idade ou glicemia. Versão interna da API identificada como `22.0.0-rc1`.

## Baseline e nova execução

Windows, Python 3.12, Node 26.12.1. Ambiente virtual isolado instalado com `requirements.txt`; `pip check`: sem dependências quebradas. Dados exclusivamente fictícios, bancos temporários independentes.

| Caso | V21 (baseline) | V22 RC1 |
|---|---|---|
| Nome somente espaços | Aceito (201) | Rejeitado (422) |
| Telefone com 3 dígitos | Aceito (201) | Rejeitado (422) |
| CEP incompleto | Aceito (201) | Rejeitado (422) |
| Edição com nome nulo | Erro de integridade SQL | Rejeitada (422) |
| Data inválida/futura | Rejeitada | Rejeitada |
| Idade, aniversário hoje/amanhã | OK | OK |
| Peso 70 kg, altura 175 cm | IMC 22,86 | IMC 22,86 |
| Glicemia 95 mg/dL, jejum, horário com fuso; histórico | OK | OK |
| Medidas inválidas; filtro histórico invertido | Rejeitadas | Rejeitadas |
| Campos telefônicos, CEP e medidas cifrados no SQLite | OK | OK |
| Normalização e limpeza de campos opcionais | Não testada na baseline | OK |

Baseline: cinco grupos, três falhas de asserção, um erro de integridade e erro do encerramento do teste (conexão SQLite do teste não fechada, corrigida na suíte). Após mudança: seis grupos aprovados, onze verificações JS de máscaras/calendário aprovadas, inicializador com porta padrão ocupada e cinco rotas aprovado. Inicialização e cinco rotas em aproximadamente 2,55 s nesta máquina; não é benchmark comparativo. Migrações a partir de banco vazio aprovadas. Avisos não bloqueantes de depreciação de ReportLab e Starlette; registrados para revisão de dependências.

## Backlog V22

| Item | Estado e evidência |
|---|---|
| Auditoria / bugs | Iniciada; quatro falhas do cadastro reproduzidas e corrigidas. Auditoria completa permanece aberta. |
| Data, telefone, CEP | Máscaras já existem em `gestao20.js`; onze asserções OK. Backend reforçado. Colagem e edição no navegador, CEP remoto/offline ainda não validados. ViaCEP já possui timeout de 8 s e fallback manual; não duplicado. |
| Idade e IMC | Já implementados e testados no backend, preservados. |
| Campos obrigatórios | Nome possui asterisco e `required` na interface; validação no servidor corrigida. Feedback visual precisa de teste manual. |
| Glicemia | Unidade, contexto, tipo, horário, validação e persistência confirmados; histórico e cifragem testados. |
| Temas | Claro, escuro e Clínica existentes; preferência persistida por script. Inspeção visual, contraste, foco e mapa ainda pendentes. |
| Tela inicial | Já é de largura ampla, possui atalhos e regras responsivas. Sem redesign sem evidência visual. Testar 1366×768, 1920×1080, janela pequena e zoom. |
| Desempenho | Smoke test de inicialização aprovado; perfil de carga e comparação V21/V22 pendentes. |
| Segurança / criptografia | Cifragem Fernet seletiva confirmada; não é criptografia integral. A edição local continua sem login; nomes, certos dados e informações de avaliação permanecem em claro. Chave divergente, backups/restauração, logs HTTP, permissões, atualização de dependências e proteção do disco precisam de revisão. Não utilizar dados reais. |
| Instalação | Ambiente Python 3.12 e dependências instalados; migrações limpas, rota de saúde, inicializador e fallback de porta testados. Ainda não executado o `.cmd` completo em instalação Windows sem ambiente existente, nem migração de cópia V21 com dados. |

## Reproduzir testes

No Windows, a partir de `aplicativo`, após instalar Python 3.12 e Node:

```bat
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -B tests\test_stability.py
node tests\test_masks.mjs
.venv\Scripts\python.exe -B tests\test_launcher.py
```

Não aponte os testes para a pasta de produção. A V22 cria `%LOCALAPPDATA%\Sintomar-22-Stability` ao executar com argumentos padrão. Para experimentar com dados separados, use `Abrir-Sintomar.cmd --dados C:\Sintomar-Demo-V22`.

## Próximos passos antes de concluir a V22

1. Testes manuais no navegador dos formulários, modo claro/escuro/Clínica, tela inicial e mapa corporal; imagens de evidência sem dados pessoais.
2. Testes de ViaCEP offline e de edição manual; histórico, biblioteca, avaliação e relatórios PDF/CSV.
3. Verificação de instalação, backup/restauração e migração em cópia sintética V21; revisão de permissões e segurança da edição local.
4. Perfil de desempenho e dependências, documentação final e aprovação humana antes de eventual publicação.

Não constitui aprovação de release final, certificação de segurança, conformidade LGPD ou validação clínica.

## Etapa 2 — RC2: validação no navegador e recuperação de dados

Ambiente: Windows, Microsoft Edge (Playwright, execução headless), Python 3.12, perfil novo e banco exclusivamente fictício em pasta temporária. O teste usa uma falha de rede simulada apenas para ViaCEP; nenhum CEP de paciente é enviado ao serviço externo. Não houve publicação nem alteração no repositório remoto.

### Falhas reais encontradas e correções

- `frontend/dist/assets/banner18.css`: texto do botão superior Acessar sistema ficava praticamente ilegível no tema claro. Cor branca e fundo verde escuro explícitos. A captura após correção confirma visibilidade; teste de contraste computado >=4,5 em todos os temas.
- `frontend/dist/assets/refinement.css`: o fundo claro fixo destoava da avaliação escura. O mapa acompanha o fundo do tema escuro, e os controles não selecionados usam a cor de texto do tema. Contraste medido do controle Costas: 11,92:1 após transição.
- `backend/app/main.py` e `README.md`: identificação RC2. Nenhuma mudança de motor ou banco.

### Evidências e resultado

| Verificação | Resultado |
|---|---|
| Tela inicial, claro/escuro/Clínica, 1366×768, 1920×1080 e 390×844 | 9 combinações; persistência após recarga, sem overflow horizontal da página inicial. |
| Cadastro | Nome, data e idade exibida; telefone e CEP mascarados; resposta API 201; paciente exibido na ficha. |
| ViaCEP offline simulado | Mensagem de indisponibilidade e edição manual do endereço OK. |
| Avaliação | Seleção de paciente, peso 70 kg, altura 175 cm, IMC 22,86, temperatura e glicemia; alternância frente/costas e tema; salvamento API 200 e registro visível no histórico. |
| Biblioteca | 29 fichas exibidas; busca por Tétano reduz a lista para 1. |
| Relatório de turno | Resumo e downloads PDF/CSV funcionais; verificação básica da assinatura PDF e ausência do nome fictício em bytes dos arquivos. |
| JavaScript | Nenhuma exceção não tratada no fluxo final. |
| Backup/restauração | Backup manual gerado e integridade verificada; alteração fictícia posterior revertida, nome e telefone recuperados com a chave correspondente, cópia de segurança criada e PRAGMA integrity_check OK. |
| Suíte de servidor | 7 grupos de regressão aprovados em RC2, incluindo backup/restauração. |

O teste inicial do navegador teve timeout porque sua própria saída do servidor não era drenada; o coletor de saída foi corrigido. Uma segunda execução usava seletor de acessibilidade CEP exato, que muda com a mensagem de status; e a ação de avaliação sem sintomas era Salvar medidas. Esses três problemas eram do teste, não falhas do cadastro. A execução final ocorreu sem falha.

Reprodução adicional no ambiente de testes (não necessário para executar o aplicativo):

```bat
.venv\Scripts\python.exe -m pip install playwright
.venv\Scripts\python.exe -B tests\test_browser.py caminho-das-evidencias
```

O teste usa Edge instalado e gera capturas opcionais. Continuam pendentes a avaliação de acessibilidade completa, validação de todos os estados e resoluções das telas internas, ViaCEP real (sucesso/inexistente), teste do motor com sintomas e marcação de regiões, carga comparativa, instalação `.cmd` em ambiente limpo, cópia/migração V21 e revisão de segurança/LGPD. A recuperação com chave correspondente não substitui teste de perda de chave nem criptografia integral. V22 permanece candidata, não validada para uso clínico e sem autorização de publicação.

## Etapa 3 — RC3: segurança, compatibilidade, dependências e desempenho

### Alterações realizadas

- `iniciar.py`: valida a chave Fernet antes de abrir o banco, verifica amostras de colunas cifradas e interrompe a abertura quando a chave é ausente, inválida ou divergente. Fecha explicitamente conexões SQLite usadas na pré-abertura e no backup pré-migração. Respostas da API recebem `Cache-Control: no-store`; log HTTP de acesso do servidor distribuído é desativado para evitar registrar termos de pesquisa e identificadores em URLs. Auditoria das operações permanece.
- `backend/app/crypto.py`: campo com token reconhecível que não pode ser decifrado não é mais retornado como dado clínico; texto legado continua compatível. A verificação inicial é por amostra, não uma análise criptográfica integral de todos os valores.
- `requirements.txt`: atualização após varredura de dependências. FastAPI 0.115.0 -> 0.165.0, Starlette 0.38.6 -> 1.10.0 (agora explicitamente fixada), cryptography 43.0.3 -> 50.0.2, python-dotenv 1.0.1 -> 1.2.4. Demais requisitos diretos preservados.
- `tests/test_release.py` e `tests/test_clean_install.py`: novas verificações reproduzíveis. README e versão da API atualizados para RC3.

### Segurança e dependências

O `pip-audit` 2.10.1, executado contra as dependências declaradas antes da atualização, relatou 26 ocorrências em 3 pacotes (com identificadores repetidos na saída). Depois da atualização, relatou `No known vulnerabilities found`; `pip check` não apontou incompatibilidades. Isso significa ausência de avisos conhecidos retornados nessa consulta em 30/11/2026, não certificação de segurança do aplicativo.

| Verificação | Resultado |
|---|---|
| Chave correta e dados cifrados | Consulta e recuperação aprovadas. |
| Chave ausente, divergente ou inválida | Abertura recusada, hash dos bancos de teste preservado. |
| Cache da API | Cabeçalho no-store confirmado. |
| Proteção de dados | Continua cifragem seletiva, sem mudança de schema e sem acesso aos dados reais. |
| Dependências | Nova varredura sem ocorrências conhecidas; pip check sem falhas. |

### Compatibilidade e migração

ZIP de referência `Sintomar-GitHub.zip` da pasta de downloads com o mesmo SHA-256 do anexo original (`DC337B65CA1A64572D244F38025EF9DEB353B5677DB40327DE71855B21693012`). Uma cópia extraída foi executada em ambiente temporário e recebeu 100 pacientes sintéticos e 1 avaliação de medidas. Após fechar a V21, foi copiada a pasta de dados inteira para outro local. A RC3 abriu a cópia e preservou os 100 cadastros, telefone cifrado, glicemia e IMC. A verificação de integridade SQLite passou; o hash do banco original sintético e da chave não mudou. V21 e RC3 têm a mesma revisão de banco `200000000001`, portanto esse caso é compatibilidade, não alteração de schema.

Uma segunda cópia sintética foi posicionada na revisão anterior `150000000001`, utilizando a migração existente. A RC3 executou a atualização real até `200000000001`, preservou registros e criou backup pré-migração automático. O backup passou no PRAGMA de integridade e manteve a revisão anterior. Não houve downgrade ou alteração na instalação V21 real.

### Desempenho (amostras locais)

12 solicitações sequenciais por rota, 100 pacientes e uma avaliação, Windows e Python 3.12. Primeira comparação, com bibliotecas originais da V21 em ambos os processos, antes da atualização de dependências:

| Rota | V21 mediana | V22 mediana |
|---|---:|---:|
| Listagem de 100 pacientes | 79,9 ms | 80,1 ms |
| Pesquisa de paciente | 32,0 ms | 40,7 ms |
| Histórico | 30,8 ms | 31,3 ms |
| Biblioteca (29 fichas) | 30,9 ms | 31,4 ms |

Na execução final, ambos os códigos utilizaram as dependências atualizadas da RC3 para isolar diferenças de código: mediana V21/RC3 da listagem 81,7/71,3 ms, pesquisa 31,1/25,1 ms, histórico 16,1/16,7 ms, biblioteca 8,7/6,0 ms; inicialização 3,09/2,36 s. São medidas locais exploratórias e variáveis, não um compromisso de desempenho. Não foi detectado gargalo consistente que justificasse reescrever o motor ou o armazenamento nesta etapa. Carga maior/concorrrente permanece em aberto.

### Regressão final

- Sete grupos de testes do backend (incluindo backup/restauração), onze verificações JS, inicializador e fallback de porta aprovados com novas dependências.
- Fluxo final no Edge após atualização: temas e contraste, cadastro, CEP offline simulado, avaliação e histórico, biblioteca e exportação PDF/CSV aprovados; sem exceções JS não tratadas.
- Teste de instalação via `Abrir-Sintomar.cmd` em cópia descartável e com caminhos contendo espaços, aprovado com dependências atualizadas: 39,53 s para instalação/inicialização e 4,05 s para reabertura com índice pip desativado. Não utiliza a pasta de dados padrão.

Reprodução adicional, no diretório `aplicativo`:

```bat
.venv\Scripts\python.exe -B tests\test_release.py C:\copia-v21\aplicativo
.venv\Scripts\python.exe -B tests\test_clean_install.py
```

### Decisão e limitações

RC3 é uma candidata tecnicamente mais sólida para testes de demonstração. Ainda não constitui certificação de segurança, conformidade LGPD ou validação clínica. O aplicativo local não possui login nem criptografia integral de banco; aperfeiçoamento de permissões, autenticação, proteção de backups, verificação de integridade integral e controles profissionais devem permanecer no planejamento V25–V30. Ainda faltam validação de acessibilidade ampla, ViaCEP real, fluxos clínicos completos com sintomas e marcação, teste de carga maior e aprovação humana para encerramento/publicação. V21 original e GitHub permanecem intactos.

## Etapa 4 — aceitação final e passagem para V23

Ambiente Windows, Edge, Python 3.12. Bancos isolados, dados exclusivamente fictícios; nenhum repositório remoto alterado. As etapas RC1–RC3 são históricas e as pendências listadas nelas foram reavaliadas abaixo.

### Fluxo de aceitação

| Teste | Evidência |
|---|---|
| Cadastro e calendário | 31/02 rejeitado; data bissexta válida aceita; edição manual persistida. |
| ViaCEP | Consulta pública independente de CEP 01001000 retornou cidade/UF esperadas, e 99999999 retornou erro. Navegador: respostas de sucesso/inexistente simuladas, preenchimento automático de cidade/UF e fallback manual aprovados; offline simulado já aprovado na RC2/RC3. |
| Avaliação completa | Seleção de sintoma, negação de outro, caracterização, observação fictícia, marcação de região e intensidade; chamada API 200 e conteúdo persistido. Teste funcional, sem validar interpretação clínica. |
| Histórico | Detalhe reaberto a partir da avaliação salva; contexto, sintomas presentes/negados e mapa preservados. |
| Exportações | PDF individual, PDF da avaliação e mapa PNG retornados; assinaturas dos arquivos conferidas. PDF/CSV agregado já testados. |
| Layout | 60 combinações (cinco telas internas, três temas, quatro resoluções 1920×1080, 1366×768, 1093×614 e 390×844), sem overflow horizontal de página. Janela reduzida não equivale a teste real de zoom do navegador. |
| Acessibilidade básica | Foco visível via teclado e acionamento do menu por Enter, com aria-expanded alternando corretamente. Não substitui auditoria formal. |
| JavaScript | Nenhuma exceção não tratada na execução final do fluxo. |
| Carga moderada local | 300 pacientes, 60 avaliações, 36 leituras, até 4 tarefas concorrentes; todas retornaram contagens esperadas. |

Medianas e máximos observados na carga: listagem de pacientes 643,3/858,0 ms; histórico 34,1/81,7 ms; biblioteca 14,9/23,7 ms. Não houve falhas nem evidência de gargalo que exigisse reescrita no escopo V22. Não é certificação de carga de produção.

Testes novos: `tests/test_acceptance.py` (browser, capturas opcionais) e `tests/test_load.py` (carga moderada local). As primeiras execuções corrigiram seletores do teste de Estado, placeholder e observações, sem alteração do software. Nenhuma regra clínica, schema ou algoritmo foi alterado nesta quarta etapa. Identificação de versão atualizada para `22.0.0` como release local.

Para reproduzir, após instalar os requisitos e Playwright, a partir de `aplicativo`:

```bat
.venv\Scripts\python.exe -B tests\test_acceptance.py caminho-das-evidencias
.venv\Scripts\python.exe -B tests\test_load.py
```

### Encerramento do escopo V22

Todos os itens centrais de estabilidade receberam evidências de funcionamento ou correção, sem bloqueador técnico observado nos testes sintéticos executados. O pacote passa a ser referência de desenvolvimento local, não homologação clínica ou autorização de publicação. Permanecem fora deste aceite: acessibilidade formal integral, perfis de carga de produção, criptografia integral, controle de acesso profissional e validação clínica. O autor decide quando e se publicar. O ZIP V21 e seus dados permanecem preservados; V23 deve iniciar em cópia independente, conforme `PLANO-V23.md`.
