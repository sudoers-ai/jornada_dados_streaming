# Perguntas frequentes

> ⬅️ [README principal](../README.md)

**O `make subir` demora.** Na primeira vez, o Docker baixa o Kafka, o Postgres e
monta a imagem do lab. Depois e rapido. Acompanhe com `make logs s=kafka`.

**`make status` não mostra 3 de 3.** Espere alguns segundos (o Kafka demora a
ficar saudavel) e rode de novo. Se um servico ficar vermelho: `make logs s=NOME`.

**O Kafka não sobe / o container reinicia.** Quase sempre e memoria. O Kafka roda
com heap de 512 MB; mesmo assim, feche outros programas pesados. Confira com
`make verificar`.

**Porta ocupada.** Abra o `.env` e troque a porta (ex.: `PORTA_KAFKA=9630`). As
portas desta disciplina são de 9620 a 9622.

**`UNKNOWN_TOPIC_OR_PART` ao consumir.** O topico ainda não existe: crie com
`liga.kafka_util.criar_topico` e produza antes de consumir.

**Um grupo de consumo leu menos do que o esperado.** Ele comecou do fim do
topico. Use `offset="earliest"` (ja e o padrao de `consumir`) ou um grupo novo.

**A etapa 3 (CDC) não acha o topico `loja_cdc.loja.clientes`.** Rode `make cdc`
antes, registre o conector e espere ele ficar `RUNNING` (`make logs s=connect`).

**Quero recomecar do zero.** `make limpar` apaga os volumes; `make subir` de novo.
A sua pasta `resposta/` continua.

**Mudei o relógio do computador e os tokens de conhecimento mudaram.** O relógio e os tokens de conhecimento são
do app da Jornada, não do repositório. O Cogno confere o prazo pelo lado dele.
