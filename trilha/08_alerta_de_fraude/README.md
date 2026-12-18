# 8. O alerta de fraude

> ⬅️ [README principal](../../README.md) · Etapa 8 de 8 · **conta na nota**

| | |
|---|---|
| **Você constroi** | `resposta/08_fraude.py`: a regra em tempo quase real |
| **Grava em** | `stream.alertas` |
| **Tempo** | ~45 minutos |

## Por que esta etapa existe

E o pedido da diretoria do comeco: o alerta de fraude em **segundos**, não no
dia seguinte. Juntando tudo — o log, a janela por cliente, a regra corrigida —
você monta o alerta que dispara assim que a rajada acontece, dentro da meta de
latencia (até 10 segundos do momento em que o pedido-gatilho chega).

## Sua vez

Crie **`resposta/08_fraude.py`** que:

1. le o topico `pedidos`;
2. aplica a regra de fraude (`liga.fluxo.alertas_fraude`): 4+ pedidos do mesmo
   cliente numa janela de 10 min de evento, com soma acima de R$ 2.000;
3. grava `stream.alertas(id_pedido int, latencia_s int)` com os pedidos em
   alerta e a latencia maxima observada (o tempo de processamento até o alerta).

```bash
make rodar f=resposta/08_fraude.py
make conferir e=8
```

## Como saber que deu certo

O alerta pega exatamente as rajadas de fraude, e a latencia maxima fica dentro
da meta (<= 10s). Esse e o resultado que a diretoria pediu.

## Se deu errado

| O que apareceu | O que fazer |
|---|---|
| alertas a mais ou a menos | confira a regra: janela de 10 min por cliente, 4+ pedidos, soma > R$ 2.000 |
| `latencia` acima de 10s | o processamento esta lento; leia o topico uma vez so, sem recomecar |

## Antes de seguir

* [ ] `make conferir e=8` termina com **Etapa 8 conferida**
* [ ] `make status` mostra as etapas que contam concluidas

---

# 🏁 Trilha completa

Os chamados do dia a dia (o Junior): `make cenarios`.

<!-- videos:inicio -->
## 🎬 Vídeos desta etapa

- [Tesla, Web II O  Transformando Informação em Tempo Real!](https://www.youtube.com/shorts/vgyOYsLIjG0) — corte rápido
<!-- videos:fim -->
