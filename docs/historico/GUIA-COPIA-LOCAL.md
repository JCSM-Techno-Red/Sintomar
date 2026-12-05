# Cópia e recuperação local — V26 RC2

Use exclusivamente em instalações de demonstração com dados fictícios. Feche a instalação de origem antes da operação. Execute do diretório `aplicativo` com as dependências do Sintomar instaladas. As pastas abaixo são exemplos; escolha explicitamente as pastas de teste.

```powershell
python -B copia_local.py backup --origem C:\Teste\DadosFicticios --destino C:\Teste\CopiaNova
python -B copia_local.py recuperar --origem C:\Teste\CopiaNova --destino C:\Teste\DadosRecuperados --chave C:\Teste\DadosFicticios\chave.key
python -B iniciar.py --dados C:\Teste\DadosRecuperados
```

O backup contém `sintomar.db` e `manifesto.json`; não contém chave, e não aparece no histórico do agendador interno. Guarde a chave correspondente separadamente, sob controle local. O manifesto registra SHA-256 do banco e revisão. Não é assinatura nem protege contra alteração simultânea do banco e manifesto. A recuperação verifica a integridade e amostras dos campos cifrados; em uma base sem dados cifrados, a correspondência da chave não pode ser comprovada por amostragem. A ferramenta nunca substitui uma pasta existente. Confira os registros fictícios recuperados antes de decidir qualquer procedimento posterior. Não é backup criptografado integralmente; proteja a cópia e não envie seus dados por serviços externos.
