# A evidencia de cada etapa

> ⬅️ [README principal](../README.md)

A conferencia nao olha o seu codigo: olha o **resultado** que o seu job gravou
no Postgres (schema `stream`), e compara com a conta certa, calculada dos
eventos deterministicos. O que cada etapa precisa deixar gravado:

| Etapa | Grava em | A prova |
|---|---|---|
| 1 | `stream.topico`, `stream.leitura` | o topico tem 600 eventos; dois grupos leram o fluxo inteiro |
| 2 | `stream.ordem` | cada cliente tem os pedidos na ordem do log (a chave e o id_cliente) |
| 3 | `stream.cdc_ops`, `stream.cdc_estado` | 5 inserts, 3 updates, 2 deletes; 3 clientes no estado final |
| 4 | `stream.janela` | a contagem por minuto bate com a hora do evento (soma 600) |
| 5 | `stream.janela_pontual`, `stream.atrasados` | so o pontual entra na janela; os atrasados sao contados a parte |
| 6 | `stream.consumo_firme` | total 600, 0 duplicados, lag 0 depois da queda |
| 7 | `stream.replay` | a regra antiga alerta pouco; o replay com a corrigida refaz o historico |
| 8 | `stream.alertas` | o alerta pega as rajadas, com latencia dentro da meta |

Como os eventos sao os mesmos em qualquer maquina, esses numeros sao os mesmos
para todo mundo.
