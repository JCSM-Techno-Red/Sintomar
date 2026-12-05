# Sintomar V30 — Professional Final

Data: 02/12/2026. Consolidação local de demonstração, não publicação ou validação profissional.

## Entregue

Revisão defensiva de controles HTTP da edição local, cabeçalhos de proteção e no-store; lista fixa de 36 versões de dependências de execução para Windows/Python 3.12; instalação com verificação; documentação técnica, privacidade, guia de usuário e demonstração; critérios de prontidão e pendências externas. O schema permanece `250000000002` e o motor clínico preexistente não foi alterado pela V30.

## Evidências de validação

| Verificação | Resultado |
|---|---|
| Instalação limpa final | 74,77 s, lista fixa correspondente, pip check e inventário |
| Relançamento offline | 3,51 s, marcador preservado, mudança de requisitos detectada |
| Auditoria de dependências RC1 | 36 pacotes resolvidos e 36 fixados, zero vulnerabilidades conhecidas reportadas na consulta; não garante segurança |
| Controles locais | cabeçalhos, no-store, gravação legítima, Edge aprovados |
| Estabilidade | 7/7 testes |
| Aceitação final Edge | cadastro, CEP simulado, avaliação, histórico, PDF/PNG, 60 combinações, navegação e teclado; sem overflow ou exceções |
| V28 | 63 combinações com ampliação e contraste; demo e guia fictícios aprovados |
| V25–V27 | central manual, estados e cifragem, gestão, exportação PDF/CSV e privacidade aprovados |
| V29 | preparação de atualização em cópia, revisão antiga, backup, preservação da origem e recusas aprovados |
| Cópia V29→V30 | 100 cadastros, medidas, contexto, exportação, original preservado; migração legada e chaves inválidas recusadas |
| Carga local | 300 cadastros, 60 avaliações, 36 leituras com 4 tarefas concorrentes; todas completas |

Na rodada final, medianas 1204,0 ms para listagem de cadastros, 40,4 ms histórico e 34,1 ms biblioteca, máximos 1395,1, 98,9 e 68,7 ms. Na RC2, medianas 679,2, 36,6 e 26,8 ms. Variabilidade de ambiente e concorrência impede tratar isso como garantia. Nenhum teste de produção ou de intrusão foi executado.

## Limites e entrega

Diretório padrão `%LOCALAPPDATA%\Sintomar-30-Professional-Final`; demos em `Sintomar-30-Demos`. Original e versões anteriores preservados, sem alteração de instalação em uso ou repositório remoto. O pacote é edição local de demonstração, não MSI assinado nem produto clinicamente validado. O perfil local não é autenticação profissional; segurança independente, licenças de terceiros, proteção de dados, avaliação regulatória, validação profissional e requisitos de piloto continuam pendentes. A decisão atual está em `PRONTIDAO-V30.md`: apto à demonstração técnica fictícia nos cenários testados, não autorizado para assistência, piloto real ou publicação.
