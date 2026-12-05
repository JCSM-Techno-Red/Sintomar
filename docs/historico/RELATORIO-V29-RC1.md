# V29 Deployment RC1 — instalação Windows

Data: 02/12/2026. Separada instalação explícita (`Instalar-Sintomar.cmd`) e abertura habitual. O instalador cria o ambiente local Python 3.12, instala requisitos, executa `pip check` e registra hash do arquivo de requisitos somente após sucesso. O lançador usa o marcador para evitar reinstalação desnecessária; se faltar ou divergir, executa a instalação. Não acessa dados de pacientes nessa etapa. Não é MSI ou instalador assinado.

Teste real `test_clean_install.py` em cópia descartável com caminhos contendo espaços: instalação limpa aprovada (53,61 s), reabertura com `PIP_NO_INDEX=1` aprovada (2,56 s). Adicionado teste do marcador para repetição na final. Sem dados reais ou alteração em instalação anterior; próxima etapa: atualização em cópia separada.
