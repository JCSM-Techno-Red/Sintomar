# Como contribuir

Obrigado pelo interesse no Sintomar. O projeto é uma demonstração técnica com dados fictícios, não um produto clínico validado.

1. Abra uma issue com o objetivo, ambiente e passos reproduzíveis (sem dados pessoais).
2. Crie uma branch a partir de main. Faça alterações pequenas, com uma finalidade clara.
3. Use uma instalação e dados fictícios separados; mantenha os arquivos originais intactos.
4. Execute os testes abaixo e descreva falhas e limitações.
5. Abra uma pull request com resumo, impacto, evidências e comportamento esperado. Não modifique regras clínicas sem revisão qualificada.

## Testes iniciais

Execute na raiz, com Python 3.12 e Node.js disponíveis:

```powershell
python -m pip install -r aplicativo/requirements-lock.txt
python -m pip check
python -B aplicativo/tests/test_stability.py
node aplicativo/tests/test_masks.mjs
node aplicativo/tests/test_explanation.mjs
```

Use um ambiente virtual separado para instalar dependências localmente. Testes de navegador e instalação possuem condições próprias de execução; consulte os scripts em aplicativo/tests. Não inclua ambientes virtuais, dados, chaves, backups, credenciais, arquivos pessoais ou material do TCC. Respeite as licenças de terceiros. Vulnerabilidades devem seguir [SECURITY.md](SECURITY.md).
