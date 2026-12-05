# Guia de releases

As tags abaixo correspondem aos últimos commits publicados de cada edição, sem reescrever a história. Verifique cada commit antes de criar sua tag. Não use force-push ou mova tags publicadas. Nenhuma tag ou release foi publicada por esta preparação.

| Tag | Commit | Título |
| --- | --- | --- |
| v22.0.0 | fb5fa20 | Stability |
| v23.0.0 | 8492579 | Continuity |
| v24.0.0 | e38ad62 | Intelligence |
| v25.0.0 | 166867b | Sentinel |
| v26.0.0 | aeeefc0 | Management |
| v27.0.0 | 6a6c5c2 | Insight |
| v28.0.0 | d72928b | Experience |
| v29.0.0 | 6ff6453 | Deployment |
| v30.0.0 | 4ef216a | Professional |
| v30.0.1 | f2fa554 | Maintenance |
| v30.0.5 | 8214e70 | Interactive Tutorial |
| v30.0.6 | 1a572dd | Body Model |
| v30.0.7 | fc944a7 | Interface Improvements |
| v30.0.8 | ae6e249 | Daily Records |

Exemplo para uma versão, após conferir o commit:

```powershell
git show --stat fb5fa20
git tag -a v22.0.0 fb5fa20 -m "Sintomar V22 - Stability"
git push origin v22.0.0
```

Use **Releases → Draft a new release**, selecione a tag já criada e descreva a edição. Marque como pré-lançamento experimental, com uso exclusivo de dados fictícios e sem validação clínica. O GitHub gera automaticamente arquivos do código da tag; não é necessário anexar ZIP duplicado. **Antes de compartilhar qualquer pacote adicional**, faça revisão de licenças, dados, credenciais, arquivos duplicados e conteúdo executável. Consulte [licenças](LICENCAS.md). Não apresente as capturas, testes ou releases como aprovação clínica.

Configurações que exigem acesso ao GitHub e decisão do mantenedor: habilitar relatório privado de vulnerabilidades em Security/Settings e definir a imagem social do repositório. Sugestão de imagem: screenshot atual da tela inicial (screenshots/01-inicio.png); nenhuma configuração remota foi alterada.
