# V29 Deployment RC2 — atualização em cópia

Data: 02/12/2026. Utilitário prepara versão nova em pasta inexistente, valida integridade, revisão reconhecida e chave junto à base. Apenas a cópia recebe a migração ao abrir. Não move arquivos da origem nem copia exportações físicas. Guia de atualização e recuperação incluído.

Teste `test_prepare_update.py`: base fictícia rebaixada para revisão 200000000001, preparação, migração para 250000000002, dados de origem e chave com hashes preservados, backup anterior íntegro, manutenção de cadastro/medida, recusa de destino existente/interno e revisão desconhecida. Aprovado. Sem publicação e sem dados reais.
