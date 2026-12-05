# V26 Management Final

Data: 02/12/2026. Consolidação local de demonstração, sem publicação.

## Entrega

Central Gestão local com versão instalada, revisão do banco, configuração do agendador, histórico resumido de backup e verificação rápida SQLite. Utilitário de backup manual e recuperação em nova pasta com manifestação SHA-256, chave separada e sem sobrescrita. Resumo de atividade administrativa em 7, 30 ou 90 dias, sem identificadores ou detalhes. Guia de cópia e inventário de privacidade incluídos. O diretório padrão é `%LOCALAPPDATA%\Sintomar-26-Management-Final`.

## Validação

- `test_management.py`: consulta minimizada, versão, revisão, integridade de leitura, Edge, tema escuro e 390px.
- `test_management_audit.py`: três períodos, limites, contagens, filtro do perfil e interface.
- `test_local_copy.py`: backup/recuperação em pasta nova, registro e evento preservados, chave falha ou ausente, arquivo danificado, recusa de sobrescrita e hashes de origem intactos.
- `test_stability.py`: 7/7 testes aprovados; `test_launcher.py`: inicialização, fallback de porta e cinco rotas.
- `test_release.py`: cópia V25 final → V26 final com 100 cadastros fictícios, medidas, contexto e PDF; original intacto, schema mantido `250000000002`; migração legada com backup íntegro e chaves inválidas recusadas.

Todos os testes executados aprovados. Nenhuma instalação real foi aberta ou modificada, nem houve publicação remota. Inicialização local observada V25 3,9 s e V26 2,4 s, não constitui garantia.

## Limites

Perfil único local não é autenticação. Não foram implementados usuários ou papéis reais, registro separado de clínicas, restauração destrutiva pela interface ou conformidade legal certificada. Verificação de SQLite não assegura integridade clínica nem criptográfica integral. A cópia manual não é criptografada integralmente e precisa de custódia local. A próxima versão planejada é V27 Insight, com auditoria prévia dos indicadores e relatórios já disponíveis.
