# V28 Experience RC2 — demonstração isolada

Data: 02/12/2026. O comando `Abrir-Demonstracao.cmd` inicia nova pasta sob `%LOCALAPPDATA%\Sintomar-28-Demos` com dois cadastros fictícios. Cada abertura é independente; a combinação com `--dados` é recusada. Não há criação de avaliação clínica automatizada. A página inicial e as áreas internas apresentam aviso de demonstração. As pastas de demo não são apagadas automaticamente.

Teste `test_demo.py`: duas aberturas independentes, dois exemplos fictícios, aviso e cadastro no Edge, pasta simulada normal preservada e argumento incompatível recusado. Testes com LOCALAPPDATA temporário, sem acessar instalações reais. Sem mudança de schema ou publicação.
