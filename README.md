# Sintomar V30.0.8 — Professional Tutorial (demonstração local)

**Sistema local de apoio ao registro clínico, acompanhamento de pacientes e consulta de referências em saúde.**

O Sintomar reúne ferramentas para organização de informações clínicas, registro de sintomas e sinais, acompanhamento de medições e apresentação de hipóteses por compatibilidade. Esta distribuição é uma demonstração local para Windows x64, com interface acessada pelo navegador.

> **Status:** desenvolvimento e avaliação pré-clínica. Não é um sistema de diagnóstico validado, não substitui profissionais de saúde e não deve ser utilizado para decisões clínicas reais.

## Funcionalidades

| Módulo | Recursos |
| --- | --- |
| Pacientes | Cadastro, máscaras brasileiras de data, CPF, CEP e telefone, cálculo de idade e histórico |
| Avaliação clínica | Seleção de sintomas e sinais, mapa corporal, contexto clínico e hipóteses por compatibilidade |
| Medições | Peso, altura, IMC, temperatura e glicemia com contexto e horário |
| Histórico | Avaliações anteriores, medições e acesso ao registro de origem |
| Acompanhamento longitudinal | Linha do tempo paginada, filtro de período, comparação de duas avaliações salvas e sintomas recorrentes declarados |
| Histórico do contexto | Alergias relatadas, medicamentos informados, antecedentes, exposições/hábitos e anotações por data e avaliação de origem |
| Biblioteca | Fichas clínicas, protocolos e pesquisa farmacológica |
| Gestão de turnos | Abertura, encerramento, registro de pendências e relatórios por período |
| Exportação | PDF de avaliações, ficha de cadastro, acompanhamento longitudinal com período e contexto opcional, e relatórios de turno em PDF e CSV |
| Interface | Tela inicial, temas claro e escuro |

## Transparência das hipóteses e acompanhamento

- Identificação dos termos que contribuíram para as hipóteses apresentadas.
- Distinção entre termos vinculados a fichas que não pontuaram nos resultados exibidos e termos sem vínculo de pontuação.
- Persistência desse resumo nas novas avaliações, sem reclassificação retroativa.
- Histórico de temperatura e glicemia na ficha do paciente, incluindo a medição mais recente e acesso à avaliação de origem.
- Filtro de contexto para glicemia.
- V23: comparação documental na ficha do paciente, inclusive medidas ausentes e sintomas negados; contagens por termo registrado nas até 500 avaliações mais recentes do período, sem interpretação clínica.
- RC2: histórico filtrável de declarações já salvas no contexto clínico, sem reescrever avaliações nem inferir um estado clínico atual. A janela é de até 500 avaliações recentes do período escolhido.
- RC3: ficha organizada em cinco abas, incluindo exportação longitudinal de até 50 avaliações por período. O PDF exclui dados cadastrais de contato e CPF, e o contexto é opcional. A confirmação de exportação não constitui autenticação profissional.
- V24 RC1: rastreabilidade técnica junto às novas avaliações com sintomas registrados, incluindo versão gravada do motor, identificação SHA-256 dos arquivos locais, contagens de termos e grupos equivalentes. Registros antigos não recebem metadados retroativamente. As impressões digitais não comprovam fonte científica individual nem validade clínica.
- V24 RC2: inventário agregado de metadados do acervo e resumo do preenchimento de campos opcionais nos novos registros com sintomas. As referências da biblioteca não são atribuídas às regras do motor sem evidência de vínculo; presença de um campo não comprova validade científica ou completude clínica.
- V24 RC3: apresentação explícita da origem da classificação documental (equivalências gravadas ou legado), proteção de índices da comparação e roteiro de revisão humana em `REVISAO-DOCUMENTAL-V24.md`, sem alteração de pontuação.
- V25 RC1: central de revisão documental manual, vinculada às avaliações existentes. Permite marcar por categoria e acompanhar estados pendente, revisada e resolvida, sem alertas clínicos automáticos ou mudança na avaliação original.
- V25 RC2: histórico de eventos gravados junto das mudanças, vínculo com o turno aberto quando houver, filtros por turno e acesso pela gestão de turnos. Marcações RC1 mantêm seu estado; a migração não inventa eventos passados.
- V25 RC3: histórico paginado com 20 eventos por página, sem ocultar registros anteriores; indicação de que o filtro por turno mostra o estado atual da marcação.
- V26 RC1: central Gestão local, somente consulta, com versão instalada, revisão do banco, configuração do agendador, histórico resumido dos backups e verificação rápida SQLite. Não oferece operações destrutivas ou autenticação profissional.
- V26 RC2: utilitário local `copia_local.py` cria backup manual verificado e recupera em pasta nova, preservando a origem. Não inclui a chave no backup; conserve a chave separadamente. Não há operação por HTTP.
- V26 RC3: resumo agregado de atividade administrativa e backups por 7, 30 ou 90 dias, sem identificadores, nomes ou detalhes. Inventário de limites de privacidade em `PRIVACIDADE-V26.md`.
- V27 RC1: painel de atividade administrativa com contagens por dia UTC de avaliações salvas e marcações criadas, recortes de 7/30/90 dias, barras e números. Sem novos cálculos clínicos.
- V27 RC2: exportação PDF e CSV com confirmação, apenas totais do período; contagens de 1–4 apresentadas como intervalo, sem dados individuais. Não constitui garantia de anonimização.
- V27 RC3: gráfico paginado de 15 dias, escala comum, intervalo UTC explícito, valores textuais e navegação por teclado. Recarregar ou trocar período reinicia a confirmação de exportação.
- V28 RC1: painel Acessibilidade com tamanho da interface, contraste reforçado, busca estática pelas áreas e tutorial rápido. Ctrl+Alt+H abre e Esc fecha; preferências locais sem dados de pacientes.
- V28 RC2: `Abrir-Demonstracao.cmd` ou `iniciar.py --demo` cria pasta nova com dois cadastros exclusivamente fictícios e aviso visível; nunca usa `--dados`. As pastas de demonstração são mantidas para consulta posterior, sem exclusão automática.
- V28 RC3: link de salto ao conteúdo principal por teclado e matriz de 63 combinações de largura/tema/rotas com ampliação e contraste reforçados.
- V29 RC1: instalação Windows separada com `Instalar-Sintomar.cmd`, verificação de dependências e abertura offline após instalação. Mudanças nos requisitos podem exigir reinstalação.
- V29 RC2: `preparar_atualizacao.py` prepara uma cópia com banco e chave em destino novo, valida revisão reconhecida e preserva a origem. A migração ocorre somente ao abrir essa cópia.
- V29 RC3: diagnóstico de instalação, inventário local de dependências e guia de desinstalação preservando dados.
- V30 RC1: controles defensivos da edição local, cabeçalhos de resposta, proteção de origem de gravações do navegador e lista fixa de dependências de execução. Não constitui certificação de segurança.
- V30 RC2: arquitetura técnica documentada e baseline de 300 cadastros, 60 avaliações e 36 leituras concorrentes sintéticas; evidência JSON, sem mudança no motor ou schema.
- V30 RC3: manual de usuário e guia de demonstração acessível pela busca de áreas, critérios de prontidão e pendências explícitas de avaliação externa. Não há autorização para uso assistencial, piloto real ou publicação.
- V30.0.1: diagnóstico de instalação robusto diante de marcador de requisitos ilegível, sem alteração dos registros ou da lógica clínica.
- V30.0.5: Academia Sintomar, 14 módulos, 42 exercícios com feedback e dicas, 14 bancadas (11 tipos), progresso local e visita guiada destacando controles reais. Disponível no modo normal e demonstração; os exercícios são isolados do banco.
- V30.0.6: seleção de modelo corporal Masculino/Feminino por botões segmentados no mesmo padrão Frente/Costas, com estado pressionado acessível e comportamento existente preservado.
- V30.0.7: grupo Gestão e acompanhamento no menu, ícones próprios e visual padronizado para Central de revisão, Gestão local e Atividade de registros. Nenhuma funcionalidade removida ou alterada.
- V30.0.8: Atividade de registros abre em Hoje com data/fuso local, atualização automática a cada 30 segundos enquanto visível e ao retornar à tela; exportação manual e períodos históricos mantidos. Numeração da edição omitida na interface e preservada somente na identificação técnica, código e arquivos.

Sinônimos não pontuam em duplicidade.

## Como executar

### Requisitos

- Windows x64.
- Navegador web.
- Permissão para gravar dados em `%LOCALAPPDATA%`.

Instale Python 3.12 para Windows com o inicializador `py`. O script cria um ambiente virtual e instala as dependências pela internet. A interface compilada já está incluída.

1. Extraia o ZIP completo em uma pasta.
2. Abra a pasta `aplicativo`.
3. Execute `Instalar-Sintomar.cmd` na primeira vez (ou `Abrir-Sintomar.cmd`, que instala se necessário). Nas próximas aberturas use `Abrir-Sintomar.cmd`.
4. Aguarde a abertura automática do navegador.
5. Para encerrar, pressione `Ctrl+C` na janela do servidor.

O endereço padrão é `http://127.0.0.1:5188`. Se a porta estiver ocupada, o inicializador pode selecionar outra porta disponível. Consulte o endereço exibido no terminal.

Após a instalação das dependências, a internet é necessária para a consulta de CEP pelo ViaCEP e para abrir referências externas; a execução principal é local.

## Armazenamento e backups

O aplicativo utiliza um diretório local de dados em `%LOCALAPPDATA%`. O caminho padrão da V30.0.8 é `%LOCALAPPDATA%\Sintomar-30.0.8-Professional-Tutorial`, separado das versões anteriores mesmo se estiverem abertas. Demos em `%LOCALAPPDATA%\Sintomar-30.0.8-Demos`. Não aponte a V30 para dados reais durante testes.

Uma instalação sem dados existentes cria uma base vazia.

Antes de realizar manutenção, feche o aplicativo e faça uma cópia da pasta de dados completa, incluindo `sintomar.db` e `chave.key`. Não publique esses arquivos.

Para experimentar uma cópia fictícia da RC1 ou de uma versão anterior, feche a instalação de origem antes de copiar, copie a pasta de dados inteira e utilize `--dados` apontando somente para essa cópia. A V24 mantém a verificação de amostras dos campos cifrados ao iniciar: se a chave estiver ausente, inválida ou divergente, a abertura será interrompida. Não gere uma nova chave para uma base existente; restaure o arquivo de chave original junto do banco.

Para abrir uma cópia isolada dos dados, execute no Prompt de Comando, dentro de `aplicativo`:

```bat
Abrir-Sintomar.cmd --dados "C:\Sintomar-Demo-Dados"
```

Para iniciar sem abrir automaticamente o navegador:

```bat
Abrir-Sintomar.cmd --sem-navegador
```

## Arquitetura

- **Backend:** Python 3.12, FastAPI e Uvicorn.
- **Persistência:** SQLite, SQLAlchemy e migrações Alembic.
- **Proteção de campos:** criptografia autenticada Fernet.
- **Frontend:** interface web compilada, JavaScript, HTML e CSS.
- **Integração externa:** ViaCEP para preenchimento de endereço.

```text
Sintomar/
└── aplicativo/
    ├── Abrir-Sintomar.cmd
    ├── iniciar.py
    ├── requirements.txt
    ├── backend/
    │   ├── app/
    │   └── migrations/
    ├── frontend/
    │   ├── dist/
        └── src/assets/
```

Esta distribuição contém o frontend compilado e alguns recursos de origem, não necessariamente o projeto frontend completo para recompilação.

## Segurança e privacidade

O servidor é vinculado ao endereço de loopback (`127.0.0.1`). A edição local abre sem login. Campos sensíveis selecionados são cifrados com Fernet; isso não equivale à criptografia integral do banco SQLite. O nome do paciente, por exemplo, não é cifrado pelo mecanismo de campos.

A V23 mantém a proteção da V22: evita o log de acesso HTTP do inicializador e solicita que o navegador não armazene respostas da API em cache. Essas medidas são complementares à auditoria de operações e não substituem controle de acesso, permissões de arquivos, criptografia de disco ou avaliação de segurança.

A chave é armazenada localmente em arquivo separado. Proteja o acesso à pasta de dados, aos backups e aos PDFs exportados. Não exponha esta edição à rede nem utilize dados reais em demonstrações. Não há alegação de conformidade certificada com a LGPD.

## Limitações clínicas

O motor apresenta índices de compatibilidade, não probabilidades clínicas calibradas. Os resultados podem apresentar omissões relevantes e não possuem validação clínica suficiente para uso assistencial.

A glicemia e a temperatura são registradas para acompanhamento, sem interpretação diagnóstica automática baseada exclusivamente nessas medições. A biblioteca farmacológica é informativa e não constitui prescrição, verificação individual de contraindicações ou recomendação terapêutica.

São necessárias revisão clínica independente, validação do motor e avaliação de segurança antes de qualquer implantação assistencial.

## Referências

- [Protocolos Clínicos e Diretrizes Terapêuticas — Ministério da Saúde](https://www.gov.br/saude/pt-br/assuntos/pcdt)
- [Rename 2024, 2ª edição](https://bvsms.saude.gov.br/bvs/publicacoes/relacao_nacional_medicamentos_2024_2ed.pdf)
- [ViaCEP](https://viacep.com.br/)

## Licença e autoria

Copyright © 2026 JCSM-Techno-Red.

O código do projeto acompanha a licença MIT em `LICENSE`. Dependências e materiais de terceiros conservam suas respectivas licenças. A Rename incluída no pacote é identificada na documentação como CC BY-NC-SA 4.0; observe suas condições, especialmente em redistribuições comerciais.

## Contribuições

Relatos de erros e sugestões são bem-vindos. Ao reportar problemas, informe o ambiente, os passos para reprodução e mensagens de erro, sem incluir dados pessoais, prontuários ou chaves.

---

**Sintomar — tecnologia para organização de informações clínicas, com transparência sobre seus limites.**
