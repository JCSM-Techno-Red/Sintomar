# V26 — Management

Referência: backlog Sintomar V22–V30, seção V26. Auditoria inicial: o serviço possui perfil local único sem login, histórico de backup, agendador opcional, cópia pré-migração e auditoria de pacientes; não possui central administrativa. Backup e restauração não são expostos como operações HTTP por razões de privacidade e segurança. O diretório de dados depende da instalação.

1. RC1: central de consulta, versão instalada, revisão do banco, modo local, configuração do agendador, resumo de backups sem caminhos ou mensagens internas, verificação de integridade de leitura.
2. RC2: documentar e testar backup manual e recuperação exclusivamente em cópia descartável; não expor restauração ou eliminação via interface sem autenticação.
3. RC3: inventário de permissões e privacidade, revisão de mensagens de erro e controles operacionais. O perfil único não deve ser apresentado como autenticação multiusuário.
4. Final: regressão, pacote independente e relatório, sem dados reais ou publicação.

Dados de clínica, contas e permissões reais exigem decisões de identidade e armazenamento. Nenhum sistema de autenticação ou uso profissional é pressuposto.
