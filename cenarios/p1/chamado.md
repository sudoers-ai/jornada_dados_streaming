# Dois relatorios do mesmo dia nao batem

**De:** Beto, do painel de operacoes

> O meu painel diz que entraram uns 380 pedidos hoje, mas o relatorio que a
> diretoria recebe fala em 212. E o mesmo dia, o mesmo topico 'pedidos'. Nenhum
> dos dois numeros parece o total de verdade. Um colega achou que ia "acelerar"
> os relatorios e mexeu na configuracao semana passada. O script que monta os
> dois relatorios e o `chamados/p1.py`. Da para descobrir o que houve?

**Esta resolvido quando:** cada relatorio (o painel e o da diretoria) conta o **fluxo inteiro** de pedidos, e o topico particionado nao foi alterado.

## Como resolver

1. Rode e veja os dois numeros: `make rodar f=chamados/p1.py`
2. Investigue como cada relatorio le o topico (no `chamados/p1.py` ou com `make psql`).
3. Corrija o `chamados/p1.py` e rode de novo.
4. Confira: `make conferir c=p1`

Nao mexa em `chamados.particoes`: e o topico como ele chega. O conserto e na forma como os relatorios consomem.
