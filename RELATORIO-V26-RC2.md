# V26 Management RC2 — cópia e recuperação isoladas

Data: 02/12/2026. Candidato de demonstração local.

O novo utilitário `copia_local.py` exige origem explícita e pasta de destino inexistente. A cópia SQLite é verificada, com manifesto SHA-256 e revisão. A chave não integra o backup; na recuperação, é fornecida separadamente para a nova instalação. Não há sobrescrita da origem, restauração no banco em uso, limpeza dos backups existentes ou operação HTTP. A central RC1 continua somente consulta; o utilitário não altera o histórico do agendador. O guia explica o uso fictício e os limites de amostragem criptográfica e do manifesto.

Testes `test_local_copy.py`: criação, manifesto, recuperação da avaliação e marcação cifradas, evento preservado, integridade, recusa de destino existente ou interno, chave ausente/incorreta e banco alterado, hashes originais idênticos. Regressão `test_management.py`: versão, revisão, minimização de dados, integridade somente leitura, Edge e tema escuro móvel aprovados. Nenhum dado real foi acessado; sem alterações remotas.

Próxima etapa: V26 RC3, inventário de privacidade, permissões e mensagens administrativas.
