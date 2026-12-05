# Sintomar V28 — Experience Final

Data: 02/12/2026. Edição local de demonstração. Entrega: painel Acessibilidade e atalhos com busca estática das áreas, tutorial, zoom 10/20%, contornos reforçados, preferências locais, reset e foco. Link Ir ao conteúdo principal acessível por teclado. `Abrir-Demonstracao.cmd` cria uma nova pasta com dois cadastros fictícios e aviso; recusa `--dados`. Não apaga demos automaticamente.

Validação final: `test_experience.py` aprovou busca, foco, atalho, zoom/contraste, persistência e mobile; `test_demo.py` aprovou dois lançamentos isolados e preservação da instalação simulada; `test_experience_matrix.py` aprovou 63 combinações de tema, rota e largura sem overflow ou exceções; `test_launcher.py` aprovou fallback e cinco rotas; `test_release.py` confirmou 100 cadastros fictícios de V27, medidas, contexto e PDF, schema preservado, migração legada e proteção das chaves. Todos os testes executados passaram. Sem certificação integral de acessibilidade, sem dados reais, sem publicação. Diretório normal `%LOCALAPPDATA%\Sintomar-28-Experience-Final`. V27 e anteriores preservadas.

Próximo: V29 Deployment, instalação Windows, dependências, atualização e recuperação segura.
