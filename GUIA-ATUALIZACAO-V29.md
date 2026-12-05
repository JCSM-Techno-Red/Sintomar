# Atualização em cópia separada

Use exclusivamente dados fictícios. Feche a instalação de origem e mantenha seus arquivos intactos. Extraia a nova versão em outra pasta, execute a instalação de dependências e escolha um destino novo e inexistente, fora da origem.

No diretório `aplicativo`, exemplos de comandos:

```powershell
.\.venv\Scripts\python.exe -B preparar_atualizacao.py --origem C:\Testes\DadosAntigos --destino C:\Testes\DadosNovaVersao
.\Abrir-Sintomar.cmd --dados C:\Testes\DadosNovaVersao
```

O preparador verifica integridade e versão, cria cópia somente do banco e chave correspondente; não copia relatórios, arquivos exportados ou o histórico físico de backups. Os demais arquivos permanecem na origem. Ao abrir o destino, se a revisão do banco for antiga, o aplicativo cria uma cópia pré-migração naquele destino e aplica migrações. Se falhar, mantenha a origem fechada e intacta; prepare outra pasta nova a partir de uma cópia verificada. Nunca substitua o banco original ou descarte a chave. Não é um procedimento de atualização de produção.
