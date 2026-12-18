# O historico do cliente aparece fora de ordem

**De:** Diego, da Engenharia de Dados

> No historico de um cliente, o pedido das 8h aparece ANTES do pedido das 7h: a
> ordem embaralhou. Não e todo cliente, mas são muitos. Os eventos saem do produtor
> na ordem certa; parece que o consumidor le e remonta tudo trocado. O script que
> monta o historico e o `chamados/p3.py`. Consegue deixar os pedidos de cada cliente
> na ordem em que aconteceram?

**Esta resolvido quando:** os pedidos de cada cliente aparecem na **ordem do log** (a ordem em que o produtor os publicou), e o log de entrada não foi alterado.

## Como resolver

1. Rode e veja o que sai: `make rodar f=chamados/p3.py`
2. Olhe como os pedidos são distribuidos entre as particoes (no `chamados/p3.py`): qual e a `CHAVE`?
3. Corrija o `chamados/p3.py` e rode de novo.
4. Confira: `make conferir c=p3`

Não mexa em `chamados.log_p3`: e o log como ele chega. O conserto e na escolha da chave de particao.
