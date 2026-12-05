# V26 Management RC1 — Central de consulta

Data: 02/12/2026. Candidato de demonstração local.

Auditoria do backlog V26: o sistema já tinha agendador opcional, histórico de backups, cópia pré-migração e auditoria de pacientes. A nova Gestão local exibe versão instalada, revisão Alembic, tipo de banco, configuração do agendador e até 20 registros resumidos de backup. Não expõe nomes de arquivos, caminhos, chaves, mensagens internas ou registros clínicos. A verificação rápida SQLite é somente leitura e não implica validação lógica, criptográfica ou clínica.

Não há operações de backup/restauração via HTTP, nem criação de usuários ou alegação de acesso profissional autenticado. Não há nova migração: revisão `250000000002`. Dados padrão separados em `%LOCALAPPDATA%\Sintomar-26-Management`.

Teste `test_management.py`: versão e revisão, estado vazio, fixture de backup, minimização dos campos, verificação rápida, ausência de operação POST, navegação em Edge, tema escuro, 390px e ausência de erros JavaScript aprovados. Verificação sintática dos módulos e bundle executada. Evidências usam somente dados fictícios.

Próximo: backup manual e recuperação de cópia isolada via ferramenta local documentada, sem oferecer restauração destrutiva por interface sem autenticação.
