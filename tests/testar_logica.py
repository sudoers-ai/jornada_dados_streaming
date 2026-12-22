# -*- coding: utf-8 -*-
"""
Prova o coracao da disciplina SEM subir nada: o gerador de eventos e
deterministico e a logica de referencia (liga.fluxo, liga.cdc) e a esperada.
Prova tambem que a conferencia (liga.conferir.julgar) reprova resposta errada
e aprova a certa, para cada etapa.

    make testar-logica       (ou: python3 tests/testar_logica.py)

E a garantia das "duas regras": como os eventos sao fixos, a conferencia da o
mesmo veredicto em qualquer maquina. A parte que depende do Kafka
(o seu job produzir mesmo o resultado) e provada por make testar-trilha.
"""
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from liga import cdc, conferir as cf, fluxo                      # noqa: E402
from liga.eventos import (CLIENTES_FRAUDE, FRAUDE_VALOR_ANTIGO, eventos)  # noqa: E402

V, R, F = "\033[92m", "\033[91m", "\033[0m"
falhas = []


def checar(nome, cond):
    if cond:
        print("  %sOK%s %s" % (V, F, nome))
    else:
        print("  %sXX%s %s" % (R, F, nome))
        falhas.append(nome)


def ok(linhas):
    return all(o for o, _ in linhas)


def main():
    print()
    print("Gerador de eventos")
    a, b = eventos(), eventos()
    checar("o gerador e deterministico (duas chamadas, bytes iguais)", a == b)
    checar("sao 600 eventos", len(a) == 600)
    checar("80 clientes distintos", len({e["id_cliente"] for e in a}) == 80)
    checar("o log esta ordenado por ts_log", all(a[i]["ts_log"] <= a[i + 1]["ts_log"] for i in range(len(a) - 1)))
    checar("ha eventos muito atrasados (> 120s)", sum(1 for e in a if e["atraso_s"] > 120) > 0)

    print()
    print("Logica de referencia")
    checar("a regra de fraude pega exatamente os clientes das rajadas",
           fluxo.clientes_em_alerta(a) == sorted(CLIENTES_FRAUDE))
    checar("a regra ANTIGA (valor alto demais) quase nao alerta",
           len(fluxo.alertas_fraude(a, valor_min=FRAUDE_VALOR_ANTIGO)) < len(fluxo.alertas_fraude(a)))
    pont, atr = fluxo.separar_atrasados(a)
    checar("pontuais + atrasados = 600", len(pont) + len(atr) == 600)
    checar("a contagem por minuto (evento) soma 600", sum(fluxo.contagem_por_minuto(a).values()) == 600)
    ops, estado = cdc.referencia_cdc()
    checar("o CDC de referencia: 5 inserts, 3 updates, 2 deletes", ops == {"c": 5, "u": 3, "d": 2})
    checar("o estado final do CDC tem 3 clientes", len(estado) == 3)

    print()
    print("Conferencia (julgar) reprova o errado e aprova o certo")
    _pc = fluxo.por_cliente(a)
    _c_mult = next(c for c in _pc if len(_pc[c]) >= 2)   # um cliente com 2+ pedidos
    certo = {
        1: {"total_topico": 600, "grupos": {"g1": 600, "g2": 600}},
        2: {"por_cliente": fluxo.por_cliente(a)},
        3: {"ops": ops, "estado": estado},
        4: {"por_minuto": fluxo.contagem_por_minuto(a)},
        5: {"pontual_por_minuto": fluxo.contagem_pontual_por_minuto(a), "atrasados": len(atr)},
        6: {"total": 600, "duplicados": 0, "lag": 0},
        7: {"antes": list(fluxo.alertas_fraude(a, valor_min=FRAUDE_VALOR_ANTIGO)),
            "depois": list(fluxo.alertas_fraude(a))},
        8: {"alertas": list(fluxo.alertas_fraude(a)), "latencia_max_s": 5},
    }
    errado = {
        1: {"total_topico": 600, "grupos": {"g1": 600}},
        2: {"por_cliente": {**_pc, _c_mult: list(reversed(_pc[_c_mult]))}},
        3: {"ops": ops, "estado": {1: "Cidade Errada"}},
        4: {"por_minuto": fluxo.contagem_por_minuto(a, por="ts_log")},
        5: {"pontual_por_minuto": fluxo.contagem_por_minuto(a), "atrasados": 0},
        6: {"total": 600, "duplicados": 4, "lag": 0},
        7: {"antes": [], "depois": list(fluxo.alertas_fraude(a, valor_min=FRAUDE_VALOR_ANTIGO))},
        8: {"alertas": list(fluxo.alertas_fraude(a)), "latencia_max_s": 900},
    }
    for n in range(1, 9):
        checar("etapa %d: aprova a resposta certa" % n, ok(cf.julgar(n, certo[n])))
        checar("etapa %d: reprova a resposta errada" % n, not ok(cf.julgar(n, errado[n])))
        checar("etapa %d: reprova quando nao ha nada" % n, not ok(cf.julgar(n, None)))

    # etapa 8: a meta tem folga para uma maquina lenta, sem virar vale-tudo
    lenta = {"alertas": certo[8]["alertas"], "latencia_max_s": 25}
    checar("etapa 8: aprova o alerta de uma maquina lenta (25 s)", ok(cf.julgar(8, lenta)))
    checar("etapa 8: reprova acima da meta (31 s)",
           not ok(cf.julgar(8, {**lenta, "latencia_max_s": 31})))

    print()
    if falhas:
        print("%sXX %d verificacao(oes) falharam.%s" % (R, len(falhas), F))
        return 1
    print("%sOK logica e gerador consistentes (%d verificacoes).%s" % (V, 11 + 26, F))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
