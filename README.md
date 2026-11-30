# Sintomar

![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57)
![Platform](https://img.shields.io/badge/Platform-Windows-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Development-orange)

**Sistema local de apoio ao registro clínico, acompanhamento de pacientes e consulta de referências em saúde.**

O Sintomar reúne ferramentas para organização de informações clínicas, registro de sintomas e sinais, acompanhamento de medições, consulta de referências e apresentação de hipóteses por compatibilidade.

A aplicação integra diferentes recursos em uma interface web centralizada, executada localmente no computador.

> **Aviso:** projeto em desenvolvimento e avaliação pré-clínica. Não constitui um sistema de diagnóstico validado, não substitui profissionais de saúde e não deve ser utilizado para decisões clínicas reais.

---

## Demonstração visual

Capturas reais do Sintomar em execução, utilizando o tema escuro.

### Tela inicial

![Tela inicial](screenshots/inicio.jpeg)

### Avaliação clínica e mapa corporal

![Avaliação clínica](screenshots/avaliacao.jpeg)

### Gestão de pacientes

![Pacientes](screenshots/pacientes.jpeg)

### Histórico de avaliações

![Histórico](screenshots/historico.jpeg)

### Biblioteca de condições clínicas

![Biblioteca](screenshots/biblioteca.jpeg)

### Estatísticas

![Estatísticas](screenshots/estatisticas.jpeg)

### Gestão e relatório de turnos

![Relatório de turno](screenshots/relatorio.jpeg)

As imagens apresentadas não contêm dados reais de pacientes.

---

## Funcionalidades

| Módulo | Recursos |
|---|---|
| Avaliação clínica | Registro de sintomas, sinais e hipóteses por compatibilidade |
| Mapa corporal | Seleção interativa de regiões corporais |
| Pacientes | Cadastro, pesquisa e acompanhamento |
| Medições | Peso, altura, IMC, temperatura e glicemia |
| Histórico | Consulta de avaliações e medições anteriores |
| Biblioteca | Fichas clínicas e referências |
| Farmacologia | Pesquisa por princípio ativo e protocolos |
| Estatísticas | Indicadores gerais do sistema |
| Gestão de turnos | Abertura, encerramento e registro de pendências |
| Exportação | Relatórios em PDF e CSV |
| Personalização | Temas claro, escuro e Clínica |
| Endereços | Preenchimento por CEP através do ViaCEP |

## Base de conhecimento

O catálogo apresentado pelo sistema contém:

- 123 condições catalogadas no motor.
- 83 condições físicas.
- 40 condições mentais.
- 1.241 sintomas catalogados.
- 29 fichas na biblioteca de condições com fontes.

Esses números representam o conteúdo catalogado, não uma comprovação de cobertura ou precisão clínica.

## Avaliação assistida

O sistema permite:

- Selecionar sintomas observados.
- Registrar sintomas explicitamente negados.
- Identificar regiões corporais.
- Registrar informações clínicas complementares.
- Consultar hipóteses por compatibilidade.
- Identificar os termos que contribuíram para os resultados.
- Consultar avaliações anteriores.

Os índices apresentados não representam probabilidades diagnósticas calibradas. Termos equivalentes não pontuam em duplicidade.

## Cadastro e acompanhamento

- Cadastro de pacientes.
- Cálculo automático de idade.
- Máscaras brasileiras para datas, CPF, CEP e telefone.
- Consulta de endereço pelo ViaCEP.
- Histórico de avaliações.
- Registro de temperatura e glicemia.
- Cálculo automático do IMC.
- Consulta de medições anteriores.

## Biblioteca clínica e farmacológica

A biblioteca reúne ferramentas para consulta de informações e referências:

- Fichas de condições com fontes.
- Condições catalogadas pelo motor.
- Medicamentos relacionados a sintomas.
- Índice por princípio ativo.
- Pesquisa farmacológica.
- Protocolos por condição.

O conteúdo possui finalidade informativa e não constitui prescrição ou recomendação terapêutica.

## Personalização

O Sintomar disponibiliza três temas:

- **Claro:** interface convencional.
- **Escuro:** interface com luminosidade reduzida.
- **Clínica:** identidade visual alternativa em tons de azul.

A barra lateral pode ser recolhida para ampliar a área de trabalho.

---

## Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python 3.12 | Linguagem principal |
| FastAPI | API e backend |
| Uvicorn | Servidor local |
| SQLAlchemy | Persistência e ORM |
| SQLite | Banco de dados |
| Alembic | Migrações |
| Pydantic | Validação de dados |
| Fernet | Criptografia de campos selecionados |
| JavaScript | Interatividade |
| HTML | Estrutura da interface |
| CSS | Estilização |
| ReportLab | Geração de documentos PDF |
| ViaCEP | Consulta de endereços |

## Arquitetura

A aplicação utiliza uma arquitetura local com interface web e backend Python.

```mermaid
flowchart TD
    A[Navegador] --> B[Interface Web]
    B --> C[FastAPI]
    C --> D[Motor de Compatibilidade]
    C --> E[SQLAlchemy]
    E --> F[(SQLite)]
    C --> G[Relatórios PDF e CSV]
    C --> H[Catálogo Clínico]
```

## Estrutura do projeto

```text
Sintomar/
├── README.md
├── LICENSE
├── .gitignore
├── screenshots/
└── aplicativo/
    ├── Abrir-Sintomar.cmd
    ├── iniciar.py
    ├── requirements.txt
    ├── backend/
    │   ├── app/
    │   ├── migrations/
    │   └── alembic.ini
    └── frontend/
        ├── dist/
        └── src/
            └── assets/
```

A distribuição inclui a interface compilada e recursos de origem. O projeto-fonte completo do frontend para recompilação não está necessariamente disponível nesta distribuição.

---

## Instalação e execução

### Requisitos

- Windows x64.
- Python 3.12.
- Inicializador Python `py`.
- Navegador web.
- Conexão com a internet para instalação das dependências.
- Permissão de gravação em `%LOCALAPPDATA%`.

### Clonar o repositório

```bash
git clone https://github.com/JCSM-Techno-Red/Sintomar.git
cd Sintomar
```

Também é possível baixar o projeto utilizando a opção **Code > Download ZIP** do GitHub.

### Executar

1. Abra a pasta `aplicativo`.
2. Execute `Abrir-Sintomar.cmd`.
3. Aguarde a instalação das dependências.
4. O navegador será aberto automaticamente.

O endereço padrão da aplicação é:

```text
http://127.0.0.1:5188
```

Caso a porta esteja ocupada, o inicializador poderá selecionar outra porta disponível.

### Encerrar

Pressione `Ctrl+C` no terminal do servidor.

### Execução sem abertura automática do navegador

```bat
Abrir-Sintomar.cmd --sem-navegador
```

### Execução com armazenamento isolado

```bat
Abrir-Sintomar.cmd --dados "C:\Sintomar-Demo-Dados"
```

---

## Armazenamento

Os dados são armazenados localmente no computador.

Diretório padrão:

```text
%LOCALAPPDATA%\Sintomar-GitHub
```

Uma instalação sem dados existentes cria uma base vazia.

Os arquivos de banco de dados, chaves de criptografia, registros de execução e ambientes virtuais não devem ser publicados no repositório.

## Backups

Antes de realizar manutenção, encerre a aplicação e faça uma cópia completa do diretório de dados.

Preserve especialmente:

- Banco de dados SQLite.
- Chave de criptografia correspondente.
- Backups existentes.

A perda da chave poderá impedir a recuperação dos campos criptografados.

## Segurança e privacidade

O Sintomar utiliza:

- Servidor vinculado ao endereço local `127.0.0.1`.
- Criptografia Fernet para campos selecionados.
- Armazenamento local.
- Recursos de auditoria.
- Mecanismos de backup.
- Exclusão de arquivos sensíveis do controle de versão.

### Limitações de segurança

Esta distribuição opera sem autenticação de usuários.

A criptografia de campos não equivale à criptografia integral do banco de dados. Alguns campos, incluindo o nome do paciente, permanecem sem essa proteção.

A aplicação não deve ser exposta à rede pública nem utilizada com dados reais de pacientes nesta etapa.

Não existe alegação de conformidade certificada com a LGPD.

---

## Limitações clínicas

O Sintomar é um projeto tecnológico de apoio à organização de informações clínicas.

O sistema:

- Não substitui profissionais de saúde.
- Não realiza diagnóstico médico definitivo.
- Não prescreve medicamentos.
- Não determina tratamentos.
- Não estima probabilidades clínicas validadas.
- Não possui validação clínica suficiente para utilização assistencial.

São necessárias avaliações independentes de segurança, privacidade, qualidade e desempenho clínico antes de qualquer implantação assistencial.

## Roadmap

Possíveis áreas de desenvolvimento futuro:

- [ ] Aprimoramento da segurança e autenticação.
- [ ] Criptografia integral do banco de dados.
- [ ] Ampliação da biblioteca de referências.
- [ ] Revisão independente do motor clínico.
- [ ] Aprimoramento dos indicadores estatísticos.
- [ ] Melhorias de acessibilidade.
- [ ] Expansão dos relatórios.
- [ ] Ampliação dos testes automatizados.
- [ ] Documentação técnica do frontend.
- [ ] Avaliação de requisitos regulatórios.

## Referências

- [Ministério da Saúde — Protocolos Clínicos e Diretrizes Terapêuticas](https://www.gov.br/saude/pt-br/assuntos/pcdt)
- [Rename — Relação Nacional de Medicamentos Essenciais](https://bvsms.saude.gov.br/bvs/publicacoes/relacao_nacional_medicamentos_2024_2ed.pdf)
- [ViaCEP](https://viacep.com.br/)
- [Organização Mundial da Saúde](https://www.who.int/)

## Contribuições

Sugestões, melhorias e relatos de erros são bem-vindos.

Ao relatar um problema, informe:

- Sistema operacional.
- Ambiente de execução.
- Passos para reprodução.
- Comportamento esperado.
- Mensagens de erro.

Nunca inclua dados pessoais, prontuários, bancos de dados ou chaves de criptografia.

## Licença

O código do Sintomar é disponibilizado sob a licença MIT.

Consulte o arquivo [LICENSE](LICENSE).

Dependências e materiais de terceiros permanecem sujeitos às respectivas licenças.

A Rename incluída na distribuição possui condições próprias de licenciamento, incluindo restrições de uso comercial.

## Autor

**JCSM-Techno-Red**

- [GitHub](https://github.com/JCSM-Techno-Red)

Copyright © 2026 JCSM-Techno-Red.

---

**Sintomar — Tecnologia para organização de informações clínicas, com transparência sobre seus limites.**