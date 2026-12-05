# Sintomar V25 — Sentinel RC1

Data: 02/12/2026. Candidato local de demonstração, não publicado.

## Auditoria e alterações

A V24 final já possuía pendências de turno, histórico de avaliações, documentação e auditoria. Faltava uma marcação de revisão diretamente vinculada a uma avaliação. A RC1 introduz essa funcionalidade sem substituir as pendências de turno.

- Formulário no histórico de avaliação: categoria e observação opcional de até 500 caracteres.
- Central de revisão: filtros por categoria e estado, paginação de 20 registros, vínculo com a avaliação, atualização manual de estado.
- Estados: pendente, revisada, resolvida. A reabertura retorna a pendente; a resolução exige revisão prévia. Uma única marcação por categoria e avaliação.
- Base local: revisão Alembic `250000000001`, tabela independente, observação cifrada e vínculo com a avaliação e perfil local. A auditoria registra criação e transição de estado, sem incluir a observação na descrição.
- Diretório padrão independente: `%LOCALAPPDATA%\Sintomar-25-Sentinel`. Backup anterior à migração. Nenhuma avaliação anterior é alterada pela migração ou pelas marcações.

## Testes executados

Todos com registros fictícios em diretórios temporários; instalações abertas não foram acessadas.

| Teste | Resultado |
|---|---|
| `test_stability.py` | 7/7 aprovados |
| `test_sentinel.py` | API: criação, duplicata, validação, transições, filtros, nota cifrada, avaliação original intacta |
| Edge | formulário, central, filtro, revisão, resolução, reabertura, tema escuro, largura de 390 px, sem erro JavaScript |
| `test_release.py` | cópia V24 final → V25 RC1 com 100 cadastros; integridade, medidas, contexto, PDF, backup e original preservados |
| Migração legada | revisão 150000000001 → 250000000001, backup anterior íntegro |
| Chaves | ausente, incorreta e inválida: abertura interrompida, bases fictícias preservadas |
| JavaScript | verificação de sintaxe do módulo e bundle |

Inicialização observada V24 3,21 s; V25 3,96 s. Mediana da listagem de 100 cadastros V24 194,2 ms e V25 92,7 ms; medições locais isoladas, não constituem garantia de desempenho. Na primeira execução, a fixture sem temperatura não satisfazia a exigência de avaliação, e um seletor de teste de tema era ambíguo; corrigidos no teste e reexecutados com sucesso.

## Limites e continuidade

A central é exclusivamente documental e manual: não interpreta medidas, não atribui gravidade ou urgência, não gera regras farmacológicas, não recomenda condutas. O perfil local único não é autenticação profissional. A auditoria disponível utiliza o comportamento existente de melhor esforço; uma trilha de eventos dedicada e a revisão de integração com turnos ficam para a RC2. Não constitui validação clínica nem autorização para uso com pacientes reais. V24 e V21 preservadas; nenhum repositório ou serviço remoto alterado.
