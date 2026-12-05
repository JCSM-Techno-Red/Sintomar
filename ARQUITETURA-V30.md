# Arquitetura técnica — Sintomar V30

Distribuição local Windows x64, Python 3.12, dependências instaladas em `.venv` e interface compilada. O launcher vincula HTTP ao loopback, escolhe porta disponível, configura uma base SQLite e chave em pasta de dados isolada; aplica migrações Alembic com cópia prévia quando há mudança de revisão.

```text
Navegador local
  ├─ Interface compilada + módulos JS (preferências locais sem dados de pacientes)
  └─ API FastAPI /api
       ├─ Cadastros, histórico e registros de avaliações
       ├─ Revisão documental e eventos manuais
       ├─ Gestão, atividade e exportações locais
       └─ SQLAlchemy → SQLite + campos selecionados cifrados
                          └─ Backups opcionais / cópias locais verificadas
```

O perfil fixo local é dependência dos routers, não um login. `backend/app/models.py` define o esquema, `backend/migrations` versiona a estrutura, `copia_local.py` e `preparar_atualizacao.py` separam manutenção dos fluxos HTTP. `engine.py` e os acervos clínicos preexistentes não foram alterados pela V30; seus resultados não foram validados clinicamente. As exportações são locais, sem transmissão automática. ViaCEP e links de referências são recursos externos opcionais; não há sincronização remota do banco nesta distribuição.

## Dados e limites

Base SQLite e chave ficam fora do código. Alguns identificadores e conteúdos não são cifrados; backups e PDF podem conter dados sensíveis. Não publicar arquivos de dados, nem usar dados reais. A trilha de auditoria é local e não inviolável. Os cenários de teste demonstram regressão funcional, não segurança hospitalar, conformidade, confiabilidade clínica ou escalabilidade multiusuário.

## Operação e desempenho

Instalação e primeira abertura dependem do ambiente; a reabertura usa o marcador de requisitos. A listagem carrega dados de demonstração e tem custo associado ao volume e à descriptografia. Baseline com 300 cadastros, 60 avaliações, 36 leituras concorrentes (quatro tarefas) é uma medição local de pequena escala, não teste de estresse. Antes de ampliar, definir requisitos de volume, concorrência, recuperação, autenticação, monitoramento e tempo de resposta, testar com fixtures sintéticas representativas e revisar a arquitetura com responsáveis qualificados.
