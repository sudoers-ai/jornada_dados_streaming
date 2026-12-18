# O total do dia encolhe toda vez que o job reinicia

**De:** Mariana, da Plataforma de Dados

> O consumidor de pedidos cai de vez em quando (deploy, falta de memoria, o de
> sempre) e reinicia sozinho. O problema e que, depois de reiniciar, o total do
> dia vem menor: some um pedaco do meio, sempre uns 100 pedidos, e eles não
> voltam. E como se o job pulasse o trecho em que caiu. Precisamos de um consumo
> que não perca NEM duplique quando cai no meio. O script e o `chamados/s2.py`.

**Esta resolvido quando:** mesmo com a queda, `chamados.processados_s2` tem os **600 pedidos**, cada um uma vez (nada perdido, nada duplicado), e o fluxo e o ponto de queda não foram alterados.

## Como resolver

1. Rode e veja quantos sobraram: `make rodar f=chamados/s2.py`
2. Olhe a ORDEM entre gravar e confirmar o offset (no `chamados/s2.py`).
3. Corrija o `chamados/s2.py` e rode de novo.
4. Confira: `make conferir c=s2`

Não mexa em `chamados.fluxo_s2` nem em `chamados.falha_s2`: a queda vai acontecer de novo em producao. O conserto e na ordem entre gravar e confirmar.
