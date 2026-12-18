# O alerta de fraude chega com horas de atraso

**De:** Marta, do antifraude

> O alerta de fraude so aparece de manha, com a fraude de ontem. Essa semana a
> gente so viu a rajada depois que o prejuizo ja tinha saido. Eu preciso do
> alerta sobre o movimento de **hoje inteiro**, não sobre um lote velho.
> O script de alerta e o `chamados/j1.py`. Da uma olhada?

**Esta resolvido quando:** `chamados.alertas_j1` tem os alertas calculados sobre o **fluxo inteiro** de eventos (não so o lote de ontem), e o lote de entrada não foi alterado.

## Como resolver

1. Rode e veja o que sai: `make rodar f=chamados/j1.py`
2. Corrija o `chamados/j1.py` e rode de novo.
3. Confira: `make conferir c=j1`

Não mexa em `chamados.lote_batch`: ele e so a foto de ontem. O alerta tem que
olhar o fluxo todo (os eventos em `dados/eventos.jsonl`).

<!-- videos:inicio -->
## 💡 Dica de apoio (grátis)

Esta dica é grátis: o material explica o conceito por trás do chamado, não a resposta.

- [Streaming de Dados](https://www.youtube.com/shorts/4Sd3pMO16Ak) — corte rápido
<!-- videos:fim -->
