**Dica 3: como resolver.** Troque a fonte do movimento: em vez de ler
`chamados.lote_batch`, leia todos os eventos com `liga.kafka_util.carregar_eventos()`
(o fluxo em `dados/eventos.jsonl`). O resto do script continua igual: `alertas_fraude`
sobre o fluxo inteiro ja da o resultado certo.
