# Sintomar

![Sintomar - demonstração experimental](screenshots/capa.svg)

**Organização de informações clínicas, acompanhamento de registros e aprendizagem interativa.**

`Python 3.12` · `FastAPI` · `JavaScript` · `SQLite` · `Windows` · `MIT`

O Sintomar é um sistema experimental que funciona localmente no computador, com interface no navegador. Reúne cadastro, histórico, organização de sintomas e medições, referências documentais, gestão de registros e uma academia interativa para conhecer seus recursos.

> [!IMPORTANT]
> **Demonstração técnica com dados fictícios.** O Sintomar não é um sistema de diagnóstico validado, não substitui profissionais de saúde e não deve ser utilizado com pacientes reais, para prescrição ou decisões clínicas.

[O projeto](#o-projeto) · [Funcionalidades](#funcionalidades) · [Academia](#academia-sintomar) · [Instalação](#instalação) · [Arquitetura](#arquitetura) · [Segurança](#segurança-e-privacidade) · [Histórico](#histórico-de-desenvolvimento)

## O projeto

O objetivo do Sintomar é experimentar formas de organizar informações e apresentar recursos de consulta e acompanhamento em um ambiente local. A interface oferece temas, navegação por teclado e uma alternativa de demonstração isolada.

![Tela inicial do Sintomar](screenshots/01-inicio.png)

Capturas da edição atual, feitas em uma demonstração isolada, exclusivamente com dados fictícios. Clique na imagem para ampliar.

### Galeria de telas

<details>
<summary>Cadastros e ficha do paciente (7 telas)</summary>

| Pacientes | Novo cadastro |
| --- | --- |
| [![Pacientes](screenshots/02-pacientes.png)](screenshots/02-pacientes.png) | [![Novo cadastro](screenshots/03-novo-cadastro.png)](screenshots/03-novo-cadastro.png) |
| **Ficha — Atendimentos** | **Ficha — Medidas** |
| [![Atendimentos](screenshots/04-ficha-atendimentos.png)](screenshots/04-ficha-atendimentos.png) | [![Medidas](screenshots/05-ficha-medidas.png)](screenshots/05-ficha-medidas.png) |
| **Ficha — Contexto clínico** | **Ficha — Cadastro** |
| [![Contexto clínico](screenshots/06-ficha-contexto.png)](screenshots/06-ficha-contexto.png) | [![Cadastro](screenshots/07-ficha-cadastro.png)](screenshots/07-ficha-cadastro.png) |
| **Ficha — Exportação** | |
| [![Exportação](screenshots/08-ficha-exportacao.png)](screenshots/08-ficha-exportacao.png) | |

</details>

<details>
<summary>Avaliação, mapa corporal e histórico (5 telas)</summary>

| Avaliação | Avaliação com cadastro selecionado |
| --- | --- |
| [![Avaliação](screenshots/09-avaliacao.png)](screenshots/09-avaliacao.png) | [![Avaliação com cadastro](screenshots/10-avaliacao-cadastro-selecionado.png)](screenshots/10-avaliacao-cadastro-selecionado.png) |
| **Histórico** | **Detalhe do registro** |
| [![Histórico](screenshots/12-historico.png)](screenshots/12-historico.png) | [![Detalhe do registro](screenshots/13-detalhe-registro.png)](screenshots/13-detalhe-registro.png) |

**Mapa corporal interativo**

<img src="screenshots/11-mapa-corporal.png" width="250" alt="Mapa corporal interativo com seletores de modelo e vista">

</details>

<details>
<summary>Biblioteca, estatísticas e gestão (6 telas)</summary>

| Biblioteca | Estatísticas |
| --- | --- |
| [![Biblioteca](screenshots/14-biblioteca.png)](screenshots/14-biblioteca.png) | [![Estatísticas](screenshots/15-estatisticas.png)](screenshots/15-estatisticas.png) |
| **Gestão de turno** | **Central de revisão** |
| [![Gestão de turno](screenshots/16-gestao-de-turno.png)](screenshots/16-gestao-de-turno.png) | [![Central de revisão](screenshots/17-central-de-revisao.png)](screenshots/17-central-de-revisao.png) |
| **Gestão local** | **Atividade de registros** |
| [![Gestão local](screenshots/18-gestao-local.png)](screenshots/18-gestao-local.png) | [![Atividade de registros](screenshots/19-atividade-de-registros.png)](screenshots/19-atividade-de-registros.png) |

</details>

<details>
<summary>Academia, guia, visita e acessibilidade (6 telas)</summary>

| Guia da demonstração | Academia Sintomar |
| --- | --- |
| [![Guia](screenshots/20-guia.png)](screenshots/20-guia.png) | [![Academia](screenshots/21-academia-sintomar.png)](screenshots/21-academia-sintomar.png) |
| **Academia — Exercício de revisão** | **Visita guiada** |
| [![Exercício de revisão](screenshots/22-academia-bancada.png)](screenshots/22-academia-bancada.png) | [![Visita guiada](screenshots/23-visita-guiada.png)](screenshots/23-visita-guiada.png) |
| **Ajuda** | **Acessibilidade e atalhos** |
| [![Ajuda](screenshots/24-ajuda.png)](screenshots/24-ajuda.png) | [![Acessibilidade](screenshots/25-acessibilidade.png)](screenshots/25-acessibilidade.png) |

</details>

<details>
<summary>Temas da interface (2 telas adicionais)</summary>

| Escuro | Clínica |
| --- | --- |
| [![Tema escuro](screenshots/26-tema-escuro.png)](screenshots/26-tema-escuro.png) | [![Tema Clínica](screenshots/27-tema-clinica.png)](screenshots/27-tema-clinica.png) |

O tema claro está representado nas demais imagens.

</details>

As capturas antigas foram preservadas no [histórico de imagens](screenshots/historico-v21/).

## Funcionalidades

| Área | Recursos |
| --- | --- |
| Cadastros | Formulários, formatos brasileiros de data/CPF/CEP/telefone, idade e consulta de fichas. |
| Avaliação documental | Sintomas, sinais, mapa corporal frente/costas e modelos masculino/feminino, contexto e índices de compatibilidade. |
| Medições | Peso, altura, IMC, temperatura e glicemia com contexto, horário e histórico. |
| Acompanhamento | Linha do tempo paginada, filtros, comparação documental e histórico de declarações. |
| Biblioteca | Fichas, protocolos e pesquisa de referências farmacológicas. |
| Central de revisão | Marcações manuais, categorias, estados, histórico de eventos e vínculo com turnos. |
| Gestão local | Consulta de integridade SQLite, backups e informações da instalação. |
| Atividade de registros | Contagens do dia local, atualização automática, gráficos históricos e exportação confirmada. |
| Turnos e relatórios | Abertura, pendências, encerramento, PDF e CSV conforme o tipo de relatório. |
| Acessibilidade | Temas claro, escuro e Clínica, contraste, ampliação, teclado e busca de áreas. |
| Academia | Tutorial, exercícios, dicas, feedback, bancada prática e visita guiada. |

<details>
<summary>Como funcionam os registros, a revisão e os indicadores</summary>

- O motor indica quais termos contribuíram para as compatibilidades; distingue termos sem vínculo dos que não pontuaram. Sinônimos não pontuam em duplicidade.
- A origem documental inclui identificação técnica do motor e impressões SHA-256 de arquivos locais em novos registros com sintomas; isso não comprova validade científica. Registros antigos não são reclassificados retroativamente.
- A comparação e o contexto consultam até 500 avaliações recentes do período; o PDF longitudinal inclui até 50 avaliações, exclui contato e CPF e permite escolher se inclui contexto.
- A Central de revisão é manual: pendente, revisada e resolvida são estados documentais, não alertas de urgência. Eventos são paginados de 20 em 20; o filtro por turno mostra o estado atual.
- A Gestão local é somente consulta. Cópia e recuperação são realizadas por utilitários locais, sem operação destrutiva pelo navegador.
- A atividade abre em **Hoje**, no fuso local do navegador, atualizando a consulta a cada 30 segundos enquanto visível e ao retornar à tela. Não cria registros clínicos ou arquivos automaticamente. Os períodos históricos de 7, 30 e 90 dias usam UTC; o gráfico é paginado.
- Exportações administrativas PDF/CSV exigem confirmação e minimizam detalhes; pequenas contagens (1–4) são representadas por intervalo. Isso não garante anonimização.
- Algumas exportações individuais contêm dados pessoais. Use apenas dados fictícios e não compartilhe chaves, bancos ou relatórios pessoais.

</details>

## Academia Sintomar

Aprenda o funcionamento do aplicativo por meio de **14 módulos, 42 exercícios e 14 bancadas práticas (11 tipos de simulação)**.

1. Abra a instalação normal ou de demonstração.
2. Clique em **Tutorial interativo** na página inicial ou nas telas internas.
3. Escolha um módulo, realize as atividades, consulte dicas e confira o feedback.
4. Use a bancada prática para experimentar sem modificar a base.
5. Se quiser, abra a visita guiada à interface real; pressione Esc para fechá-la.

<details>
<summary>Trilha completa de aprendizagem e privacidade</summary>

| Módulos 1–7 | Módulos 8–14 |
| --- | --- |
| 1. Área de trabalho | 8. Biblioteca |
| 2. Acessibilidade | 9. Central de revisão |
| 3. Pacientes | 10. Turnos |
| 4. Avaliação | 11. Atividade de registros |
| 5. Mapa e contexto | 12. Gestão |
| 6. Origem das informações | 13. Cópias e privacidade |
| 7. Histórico | 14. Modos e prontidão |

O simulador não consulta os endpoints de dados nem grava exercícios no banco. As bancadas mantêm estado em memória; o navegador guarda o progresso por endereço local, sem persistir o texto digitado. A visita real apenas destaca controles e explica seu funcionamento, sem clicar, salvar, exportar ou apagar automaticamente. Utilize o modo de demonstração para explorar essas telas.

A conclusão do tutorial não constitui certificação profissional ou clínica.

</details>

## Instalação

### Requisitos

- Windows x64 e Python 3.12 com inicializador `py`.
- Navegador web e permissão de escrita em `%LOCALAPPDATA%`.
- Internet para instalação inicial de dependências, consulta de CEP e referências externas.

### Primeira execução

Baixe o código pelo botão **Code → Download ZIP** do GitHub, extraia o pacote completo em uma pasta e abra `aplicativo/`.

| Arquivo | Quando utilizar |
| --- | --- |
| `Instalar-Sintomar.cmd` | Primeira instalação ou reparação de dependências. |
| `Abrir-Demonstracao.cmd` | Recomendado para conhecer o sistema com dois cadastros fictícios isolados. |
| `Abrir-Sintomar.cmd` | Abre a instalação normal local; instala dependências se necessário. |

O navegador abre automaticamente. O endereço padrão é `http://127.0.0.1:5188`; confira o endereço exibido no terminal se a porta estiver ocupada. Pressione **Ctrl+C** na janela do servidor para encerrar. Depois da instalação, a execução principal pode funcionar offline.

### Uso básico

Comece pelo modo de demonstração, explore os cadastros fictícios e consulte as abas de histórico e a Central de revisão. Abra a Academia para praticar sem preencher dados reais. Use a busca de áreas e atalhos **Ctrl+Alt+H**, **Esc**, **Tab** e **Enter** para navegar e acessar os ajustes de acessibilidade.

<details>
<summary>Manutenção, dados locais, backup e atualização</summary>

A instalação normal possui pasta própria em `%LOCALAPPDATA%\Sintomar-30.0.8-Professional-Tutorial`; as demos ficam em `%LOCALAPPDATA%\Sintomar-30.0.8-Demos`. Uma instalação nova sem dados cria uma base vazia. Cada demo cria uma pasta fictícia isolada, sem exclusão automática.

Feche a instalação de origem antes de copiar. Preserve juntos o banco `sintomar.db` e a chave correspondente `chave.key`, com acesso restrito. Não publique esses arquivos; não gere uma nova chave para um banco existente.

Exemplos em PowerShell, dentro de `aplicativo`, somente com dados fictícios e destinos novos:

```powershell
.\Abrir-Sintomar.cmd --dados "C:\Teste\DadosFicticios"
.\Abrir-Sintomar.cmd --sem-navegador
.\.venv\Scripts\python.exe -B setup_local.py --diagnostico
```

**Cópia e recuperação local:**

```powershell
.\.venv\Scripts\python.exe -B copia_local.py backup --origem C:\Teste\DadosFicticios --destino C:\Teste\CopiaNova
.\.venv\Scripts\python.exe -B copia_local.py recuperar --origem C:\Teste\CopiaNova --destino C:\Teste\DadosRecuperados --chave C:\Teste\DadosFicticios\chave.key
```

O backup manual contém banco e manifesto de integridade, não a chave. A recuperação não substitui pastas existentes. SHA-256 não equivale a assinatura ou criptografia integral.

**Atualizar em cópia separada:**

```powershell
.\.venv\Scripts\python.exe -B preparar_atualizacao.py --origem C:\Teste\DadosAntigos --destino C:\Teste\DadosNovaVersao
.\Abrir-Sintomar.cmd --dados C:\Teste\DadosNovaVersao
```

A migração ocorre somente quando a cópia é aberta. O preparador verifica banco e chave, mas não copia exportações e histórico físico de backups. Em caso de falha, preserve a origem e prepare outra cópia. Para desinstalar, consulte o [guia original de manutenção](docs/historico/GUIA-WINDOWS-V29.md): preserve os dados antes de remover a pasta do programa. Não há desinstalador corporativo ou serviço instalado.

</details>

## Arquitetura

| Camada | Tecnologia |
| --- | --- |
| Interface | HTML, CSS e JavaScript |
| API | Python, FastAPI e Uvicorn |
| Persistência | SQLite, SQLAlchemy e Alembic |
| Proteção de campos | Fernet |
| Endereço externo | ViaCEP |

```text
Sintomar/
├── aplicativo/
│   ├── backend/       # API, modelos, migrações
│   ├── frontend/      # Interface compilada e recursos
│   ├── tests/         # Testes automatizados
│   └── ...            # Inicialização, instalação e manutenção
├── docs/
│   └── historico/     # Documentos originais por versão
├── screenshots/
├── .gitignore
├── LICENSE
└── README.md
```

A distribuição inclui a interface compilada e alguns recursos de origem, não necessariamente o projeto frontend completo para recompilação. O [documento de arquitetura original](docs/historico/ARQUITETURA-V30.md) detalha as camadas.

## Segurança e privacidade

- Servidor limitado ao endereço local (loopback); a edição abre sem login profissional.
- Campos sensíveis selecionados são cifrados, mas o banco não é integralmente cifrado; nomes e outros metadados podem permanecer em texto claro.
- Proteções de origem de gravações HTTP, cabeçalhos defensivos e respostas da API sem cache; a política de conteúdo é parcial.
- Chaves, backups e exportações precisam de custódia local. A trilha de auditoria não é inviolável.
- As dependências de execução têm versões fixadas segundo a instalação de referência; isso não constitui certificação de segurança.

**Não exponha a instalação à rede, não utilize dados reais e não alegue conformidade certificada com a LGPD.** O motor não apresenta probabilidades clínicas calibradas; registros de glicemia e temperatura não implicam interpretação diagnóstica automática, e referências farmacológicas não são prescrição ou recomendação terapêutica.

Autenticação e autorização profissionais, segregação, segurança independente, proteção de dados, revisão de licenças, avaliação regulatória, validação clínica e eventual piloto supervisionado continuam pendentes. A disponibilização do código no GitHub não é aprovação para uso assistencial.

## Testes e estado do projeto

Resultados **históricos**, registrados em ambientes de demonstração e exclusivamente com dados fictícios. Não são garantia de desempenho, segurança ou eficácia clínica.

| Verificação | Resultado registrado |
| --- | --- |
| Estabilidade | 7 de 7 testes aprovados nas rodadas finais. |
| Interface e acessibilidade | 63 combinações de largura, tema e rotas no ciclo V28. |
| Academia | 42 exercícios e 11 tipos de bancada testados na V30.0.5. |
| Atividade diária | Fuso local, meia-noite, atualização automática, retorno de foco e exportação verificados na V30.0.8. |
| Cópia e migração | 100 cadastros fictícios, contexto e medições preservados na cópia testada. |
| Carga local | 300 cadastros, 60 avaliações e 36 leituras com quatro tarefas concorrentes na V30. |
| Dependências | A consulta histórica de 02/12/2026 informou zero vulnerabilidades conhecidas entre 36 pacotes; não é auditoria atual nem completa. |

Os testes automatizados ficam em [aplicativo/tests](aplicativo/tests/). A documentação original possui evidências, registros de falhas, correções, condições de execução e limites. Não foram realizados testes de produção ou de intrusão, nem validação clínica independente.

## Histórico de desenvolvimento

| Versão | Evolução |
| --- | --- |
| V21 | Base publicada original. |
| V22 — Stability | Estabilidade, máscaras, campos, medidas e instalação. |
| V23 — Continuity | Linha do tempo, contexto e comparação documental. |
| V24 — Intelligence | Rastreabilidade, origem documental e revisão humana. |
| V25 — Sentinel | Revisão manual, estados, eventos e turnos. |
| V26 — Management | Gestão local, integridade, cópia e privacidade. |
| V27 — Insight | Atividade agregada, gráficos e exportação minimizada. |
| V28 — Experience | Acessibilidade, busca e demonstração isolada. |
| V29 — Deployment | Instalação, atualização em cópia e inventário. |
| V30 — Professional | Controles defensivos, arquitetura e critérios de prontidão. |
| V30.0.1 | Diagnóstico de instalação e manutenção. |
| V30.0.5 | Academia e tutorial interativo. |
| V30.0.6 | Seleção padronizada do modelo corporal. |
| V30.0.7 | Interface administrativa, menu e ícones. |
| V30.0.8 | Atividade diária automática e versão oculta na interface. |

<details>
<summary>Consultar os documentos originais e o planejamento</summary>

- [Arquivo histórico completo](docs/historico/) — relatórios finais, intermediários, planos, guias e inventário.
- [Balanço V22–V30](docs/historico/BALANCO-V22-V30.md) e [critérios de prontidão](docs/historico/PRONTIDAO-V30.md).
- [Relatório V30.0.8](docs/historico/RELATORIO-V30.0.8.md) e [relatório da Academia](docs/historico/RELATORIO-V30.0.5.md).
- [Revisão documental](docs/historico/REVISAO-DOCUMENTAL-V24.md), [segurança](docs/historico/SEGURANCA-V30.md) e [privacidade](docs/historico/PRIVACIDADE-V26.md).
- [Manual original](docs/historico/MANUAL-USUARIO-V30.md), [tutorial](docs/historico/GUIA-TUTORIAL-V30.0.5.md), [cópias](docs/historico/GUIA-COPIA-LOCAL.md) e [atualização](docs/historico/GUIA-ATUALIZACAO-V29.md).
- [README anterior integral](docs/historico/README-V30.0.8-original.md).

Os documentos históricos mantêm suas datas e estados originais; eventuais menções a versões ainda não publicadas se referem à época de sua elaboração. O Git preserva os commits de cada versão.

</details>

## Manutenção do projeto

- [Contribuir](CONTRIBUTING.md) e [relatar vulnerabilidades](SECURITY.md).
- [Guia de releases](docs/manutencao/RELEASES.md) e [inventário de licenças](docs/manutencao/LICENCAS.md).
- [Testes automatizados](.github/workflows/testes.yml): estabilidade da API e verificações JavaScript em ambiente Windows. A execução no GitHub depende da publicação deste workflow.

## Referências e contribuição

- [Protocolos Clínicos e Diretrizes Terapêuticas — Ministério da Saúde](https://www.gov.br/saude/pt-br/assuntos/pcdt)
- [Rename 2024, 2ª edição](https://bvsms.saude.gov.br/bvs/publicacoes/relacao_nacional_medicamentos_2024_2ed.pdf)
- [ViaCEP](https://viacep.com.br/)

Relatos de erros e sugestões são bem-vindos. Informe a plataforma, os passos de reprodução e a mensagem de erro, sem dados pessoais, prontuários, bancos ou chaves. A presença de referências não demonstra a validade de cada regra do motor.

## Licença

Copyright © 2026 JCSM-Techno-Red. Código sob [licença MIT](LICENSE). Dependências e materiais de terceiros conservam suas próprias licenças; a documentação identifica a Rename incluída como CC BY-NC-SA 4.0. Observe as condições aplicáveis à redistribuição.

---

**Sintomar** — desenvolvimento experimental, organização da informação e transparência sobre seus limites.
