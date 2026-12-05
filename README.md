# Sintomar V22 — Stability (release local de demonstração)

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
| Biblioteca | Fichas clínicas, protocolos e pesquisa farmacológica |
| Gestão de turnos | Abertura, encerramento, registro de pendências e relatórios por período |
| Exportação | PDF de avaliações e relatórios de turno em PDF e CSV |
| Interface | Tela inicial, temas claro e escuro |

## Transparência das hipóteses e acompanhamento

- Identificação dos termos que contribuíram para as hipóteses apresentadas.
- Distinção entre termos vinculados a fichas que não pontuaram nos resultados exibidos e termos sem vínculo de pontuação.
- Persistência desse resumo nas novas avaliações, sem reclassificação retroativa.
- Histórico de temperatura e glicemia na ficha do paciente, incluindo a medição mais recente e acesso à avaliação de origem.
- Filtro de contexto para glicemia.

Sinônimos não pontuam em duplicidade.

## Como executar

### Requisitos

- Windows x64.
- Navegador web.
- Permissão para gravar dados em `%LOCALAPPDATA%`.

Instale Python 3.12 para Windows com o inicializador `py`. O script cria um ambiente virtual e instala as dependências pela internet. A interface compilada já está incluída.

1. Extraia o ZIP completo em uma pasta.
2. Abra a pasta `aplicativo`.
3. Execute `Abrir-Sintomar.cmd`.
4. Aguarde a abertura automática do navegador.
5. Para encerrar, pressione `Ctrl+C` na janela do servidor.

O endereço padrão é `http://127.0.0.1:5188`. Se a porta estiver ocupada, o inicializador pode selecionar outra porta disponível. Consulte o endereço exibido no terminal.

Após a instalação das dependências, a internet é necessária para a consulta de CEP pelo ViaCEP e para abrir referências externas; a execução principal é local.

## Armazenamento e backups

O aplicativo utiliza um diretório local de dados em `%LOCALAPPDATA%`. O caminho padrão da V22 é `%LOCALAPPDATA%\Sintomar-22-Stability`, separado da V21 e de instalações existentes. Não aponte a V22 para dados reais da V21 durante testes.

Uma instalação sem dados existentes cria uma base vazia.

Antes de realizar manutenção, feche o aplicativo e faça uma cópia da pasta de dados completa, incluindo `sintomar.db` e `chave.key`. Não publique esses arquivos.

Para experimentar uma cópia da V21, feche ambas as versões, copie a pasta de dados da V21 inteira para uma nova pasta e utilize `--dados` apontando somente para essa cópia. A RC3 verifica amostras dos campos cifrados ao iniciar: se a chave estiver ausente, inválida ou divergente, a abertura será interrompida. Não gere uma nova chave para uma base existente; restaure o arquivo de chave original junto do banco.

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

A RC3 evita o log de acesso HTTP do inicializador e solicita que o navegador não armazene respostas da API em cache. Essas medidas são complementares à auditoria de operações e não substituem controle de acesso, permissões de arquivos, criptografia de disco ou avaliação de segurança.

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
