# V25 Sentinel RC2 — histórico e turnos

Data: 02/12/2026. Edição local de demonstração.

RC1 preservada integralmente. A RC2 acrescenta uma trilha de eventos administrativos, gravada na mesma transação da criação ou mudança de estado. Registra estado anterior, novo estado, data e turno aberto quando houver. Não copia observações nem conteúdo da avaliação. A migração `250000000002` importa somente o estado conhecido da RC1, identificado como importação sem turno; não reconstrói eventos históricos.

A central apresenta até 100 eventos recentes por marcação e permite filtrar por turno com evento. O estado exibido é o atual, não um retrato do estado no encerramento do turno. A gestão de turnos fornece um link para essa consulta. Os relatórios agregados existentes permanecem independentes.

Testes em diretórios temporários: estabilidade 7/7; migração RC1 para RC2, histórico de importação, transições, criação, vínculo com turno aberto, ausência de vínculo após encerramento, filtro e navegação Edge aprovados. Regressão RC1 de formulário, estados, duplicata, cifragem, tema escuro e largura móvel aprovada. A avaliação original e a base RC1 sintética foram preservadas. Nenhum dado real ou repositório remoto utilizado.

Limites: trilha administrativa de perfil local; não é autenticação profissional nem trilha inviolável. Não há inferências clínicas, alertas de urgência ou recomendações automatizadas. Próximo: RC3, paginação e consistência da trilha e filtros.
