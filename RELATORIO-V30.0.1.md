# Sintomar V30.0.1 — manutenção pós-entrega

Data: 02/12/2026. Cópia produzida a partir da extração do ZIP V30 Professional Final, sem modificar o original, as instalações em uso ou o repositório remoto.

## Falha comprovada e correção

O diagnóstico de instalação lançava `UnicodeDecodeError` quando o marcador de requisitos continha bytes inválidos para ASCII. A V30.0.1 considera esse marcador inválido e informa que a instalação requer revisão, sem traceback; o verificador continua retornando falha controlada. Mantidas as dependências, o schema `250000000002`, os fluxos clínicos preexistentes e as regras documentais. Nova pasta padrão `%LOCALAPPDATA%\Sintomar-30-Professional-Patch1`; demos em `Sintomar-30.0.1-Demos`.

## Verificações

- Nove ZIPs V22–V30 listados e SHA-256 registrados; nenhum nome de entrada coincidiu com os padrões de banco/arquivo de chave/ambiente virtual/segredo `.env`/caminho de extração indevido. Isso não constitui inspeção de segredos em todo o conteúdo.
- V30.0.0 extraída: instalação limpa 49,42 s, reabertura offline 2,60 s, marcador, sete testes de estabilidade, controles locais e guia Edge aprovados.
- V30.0.1: `test_install_marker.py` aprovado para marcador ausente, ilegível, divergente e válido, e ambiente ausente. Sem traceback. Gestão local e demo isolada aprovadas.
- Instalação limpa V30.0.1 47,12 s, reabertura offline 2,55 s, correspondência de dependências e verificação do marcador aprovadas.
- Cópia V30.0.0→V30.0.1 com 100 cadastros fictícios, medidas, contexto e PDF, original intacto, sem mudança de schema. Migração legada com backup íntegro e chaves inválidas recusadas.

Todos os testes executados nesta revisão foram aprovados. A V30.0.1 não modifica nem substitui automaticamente instalações anteriores. A decisão de prontidão continua limitada à demonstração técnica fictícia; validação clínica, privacidade, avaliação regulatória e segurança independente permanecem pendentes. Nenhuma publicação.
