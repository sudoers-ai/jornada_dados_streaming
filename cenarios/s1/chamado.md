# O replay dobrou os alertas de fraude

**De:** Marta, do antifraude

> A gente corrigiu a regra de fraude e mandou reprocessar a semana. Depois do replay,
> a lista de alertas quase dobrou: continuam la os alertas da regra velha, que eram
> so pedido caro sem rajada nenhuma, MAIS os novos. Eu queria a lista como se a regra
> certa tivesse rodado desde o comeco, sem o lixo do jeito antigo. O script do replay
> e o `chamados/s1.py`, e o resultado anterior esta em `chamados.alertas_estado`.

**Esta resolvido quando:** `chamados.alertas_s1` tem **exatamente** os alertas da regra corrigida sobre todo o historico (so as rajadas de fraude), sem sobra da regra antiga, e o resultado anterior em `chamados.alertas_estado` nao foi apagado.

## Como resolver

1. Rode o replay e veja o tamanho da lista: `make rodar f=chamados/s1.py`
2. Compare o que saiu com os alertas antigos (com `make psql`): `SELECT regra, count(*) FROM chamados.alertas_estado GROUP BY regra;`
3. Corrija o `chamados/s1.py` e rode de novo.
4. Confira: `make conferir c=s1`

Nao apague nem edite `chamados.alertas_estado`: ele e o resultado antigo, a foto do que o job velho deixou. Pense no que um replay de verdade faz com o historico.
