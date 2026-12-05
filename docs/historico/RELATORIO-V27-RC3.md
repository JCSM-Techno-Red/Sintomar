# V27 Insight RC3 — navegação e consistência

Data: 02/12/2026. Candidato de demonstração local.

O painel apresenta 15 dias por página, mantém escala comum em todo o período e declara datas UTC inicial e final. Valores em texto e semântica de lista complementam as barras. Troca de recorte ou atualização reinicia a confirmação de exportação e não apresenta o recorte anterior como se fosse o atual.

Teste `test_insight.py`: períodos e agregados, seis páginas de 15 dias cobrindo 90 datas únicas, limite de navegação, teclado, tema escuro, largura 390px e JavaScript sem erros. Não houve alteração de schema ou publicação. Confirmar regressão do PDF/CSV na final.
