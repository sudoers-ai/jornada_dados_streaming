# -*- coding: utf-8 -*-
"""
A prova de cada etapa da trilha.

    make conferir e=4        confere a etapa 4
    make conferir            confere todas

A conferencia NAO olha o seu codigo: olha o RESULTADO que o seu job de
streaming deixou no Postgres (schema stream). Como os eventos sao
deterministicos (liga.eventos), o repositorio sabe o numero certo de cada
etapa (liga.fluxo e liga.cdc). Se o seu numero for outro, alguma coisa no job
nao e o que o roteiro pede, e a conferencia da uma pista.

O desenho e proposital para as "duas regras":
  - nenhuma etapa passa so por subir o ambiente: cada stream.* e gravado por
    um job que VOCE escreveu e rodou;
  - o resultado e o mesmo em qualquer maquina, porque os eventos sao fixos.

julgar(n, resultado) e uma funcao pura (sem banco): e ela que tests/testar_logica.py
testa com respostas certas e erradas.
"""
import sys

from liga import cdc, fluxo
from liga.comum import A, C, F, N, R, V
from liga.etapas import ETAPAS, QUE_CONTAM, nome, pasta
from liga.eventos import eventos

META_LATENCIA_S = 30          # etapa 8: o alerta tem que sair em ate 30s (folga para maquina lenta)


def _num(r, k, padrao=None):
    v = r.get(k)
    return padrao if v is None else int(v)


# ----------------------------------------------------------------- utilidades
def _norm_min(d):
    """Normaliza as chaves de minuto para 'YYYY-MM-DDTHH:MM:00' (strings)."""
    import datetime as dt
    saida = {}
    for k, v in d.items():
        if not isinstance(k, str):
            k = k.replace(second=0, microsecond=0).isoformat() if hasattr(k, "replace") else str(k)
        else:
            k = dt.datetime.fromisoformat(k).replace(second=0).isoformat()
        saida[k] = int(v)
    return saida


# -------------------------------------------------------------------- julgar
def julgar(n, resultado):
    """Compara o resultado do job (dict) com a referencia. Devolve [(ok, texto)]."""
    evs = eventos()
    if resultado is None:
        return [(False, "nada gravado em stream para a etapa %d: rode o seu job (veja %s/README.md)"
                 % (n, pasta(n)))]
    try:
        return _JULGAM[n](resultado, evs)
    except KeyError as e:
        return [(False, "o resultado da etapa %d esta sem o campo %s: siga o formato do roteiro" % (n, e))]


def _e1(r, evs):
    out = []
    total = int(r.get("total_topico") or 0)
    out.append((total == len(evs),
                "o topico pedidos tem %d eventos (esperado %d)" % (total, len(evs))))
    grupos = r.get("grupos") or {}
    ok_g = len(grupos) >= 2 and all(int(v) == len(evs) for v in grupos.values())
    out.append((ok_g, "%d grupo(s) de consumo, cada um leu o fluxo inteiro: %s"
                % (len(grupos), ", ".join("%s=%s" % (g, grupos[g]) for g in sorted(grupos)) or "nenhum")))
    return out


def _e2(r, evs):
    esperado = fluxo.por_cliente(evs)
    do_aluno = {int(k): [int(x) for x in v] for k, v in (r.get("por_cliente") or {}).items()}
    faltam = [c for c in esperado if c not in do_aluno]
    fora_de_ordem = [c for c in esperado if c in do_aluno and do_aluno[c] != esperado[c]]
    out = [(not faltam, "os %d clientes tem a sua sequencia de pedidos%s"
            % (len(esperado), "" if not faltam else " (faltam %d)" % len(faltam)))]
    out.append((not fora_de_ordem,
                "cada cliente tem os pedidos em ordem de evento%s"
                % ("" if not fora_de_ordem else ": %d cliente(s) fora de ordem (ex.: cliente %s). "
                   "A chave do topico tem que ser o id_cliente" % (len(fora_de_ordem), fora_de_ordem[0]))))
    return out


def _e3(r, evs):
    ops_ok, estado_ok = cdc.referencia_cdc()
    ops = {k: int(v) for k, v in (r.get("ops") or {}).items()}
    estado = {int(k): v for k, v in (r.get("estado") or {}).items()}
    out = [(ops == ops_ok, "as mudancas viraram eventos: %s (esperado %s)" % (ops, ops_ok))]
    out.append((estado == estado_ok,
                "o estado reconstruido tem %d cliente(s), com a ultima cidade de cada um%s"
                % (len(estado), "" if estado == estado_ok else " (esperado %s, veio %s)" % (estado_ok, estado))))
    return out


def _e4(r, evs):
    esperado = fluxo.contagem_por_minuto(evs)
    do_aluno = _norm_min(r.get("por_minuto") or {})
    out = [(sum(do_aluno.values()) == len(evs),
            "a contagem soma %d pedidos (esperado %d)" % (sum(do_aluno.values()), len(evs)))]
    igual = do_aluno == esperado
    dica = ""
    if not igual:
        porlog = _norm_min(fluxo.contagem_por_minuto(evs, por="ts_log"))
        if do_aluno == porlog:
            dica = ". Voce contou pela hora de CHEGADA (ts_log); a janela e pela hora do EVENTO (ts_evento)"
        else:
            dica = ". Os minutos nao batem com a hora do evento"
    out.append((igual, "a contagem por minuto bate com a hora do evento%s" % dica))
    return out


def _e5(r, evs):
    esperado = _norm_min(fluxo.contagem_pontual_por_minuto(evs))
    _, atr = fluxo.separar_atrasados(evs)
    do_aluno = _norm_min(r.get("pontual_por_minuto") or {})
    out = [(do_aluno == esperado,
            "a contagem usa so o que chegou dentro da tolerancia (watermark)%s"
            % ("" if do_aluno == esperado else ": nao bate com o esperado"))]
    atrasados = _num(r, "atrasados", -1)
    out.append((atrasados == len(atr),
                "os %d eventos fora da tolerancia foram contados a parte (esperado %d)"
                % (atrasados, len(atr))))
    return out


def _e6(r, evs):
    total, dup, lag = _num(r, "total"), _num(r, "duplicados"), _num(r, "lag")
    out = [(total == len(evs),
            "nada se perdeu: %s eventos processados (esperado %d)" % (total, len(evs)))]
    out.append((dup == 0, "nada duplicou depois da queda do job: %s duplicado(s)" % dup))
    out.append((lag == 0, "o atraso de consumo (lag) voltou a zero: lag = %s" % lag))
    return out


def _e7(r, evs):
    antes = set(int(x) for x in (r.get("antes") or []))
    depois = set(int(x) for x in (r.get("depois") or []))
    certo = fluxo.alertas_fraude(evs)
    out = [(len(antes) < len(certo),
            "a regra antiga (errada) alertava pouco: %d alerta(s)" % len(antes))]
    out.append((depois == certo,
                "o replay refez o historico inteiro com a regra corrigida: %d alerta(s) (esperado %d)"
                % (len(depois), len(certo))))
    return out


def _e8(r, evs):
    alertas = set(int(x) for x in (r.get("alertas") or []))
    certo = fluxo.alertas_fraude(evs)
    lat = r.get("latencia_max_s")
    out = [(alertas == certo,
            "o alerta pega as rajadas de fraude: %d alerta(s) (esperado %d)" % (len(alertas), len(certo)))]
    ok_lat = lat is not None and float(lat) <= META_LATENCIA_S
    out.append((ok_lat, "o alerta sai em tempo quase real: latencia maxima %ss (meta <= %ds)"
                % (lat, META_LATENCIA_S)))
    return out


_JULGAM = {1: _e1, 2: _e2, 3: _e3, 4: _e4, 5: _e5, 6: _e6, 7: _e7, 8: _e8}


# -------------------------------------------------------------- ler o Postgres
def ler_resultado(n):
    """Le do schema stream o que o job da etapa n gravou. None se nao houver nada."""
    from liga import pg
    try:
        if not pg.existe_tabela("stream", {1: "leitura", 2: "ordem", 3: "cdc_estado", 4: "janela",
                                            5: "janela_pontual", 6: "consumo_firme", 7: "replay",
                                            8: "alertas"}[n]):
            return None
        if n == 1:
            g = {str(k): int(v) for k, v in pg.linhas("SELECT grupo, pedidos FROM stream.leitura")}
            total = pg.valor("SELECT pedidos FROM stream.topico WHERE nome = 'pedidos'") if pg.existe_tabela("stream", "topico") else max(g.values(), default=0)
            return {"total_topico": total, "grupos": g}
        if n == 2:
            porc = {}
            for cid, pid, pos in pg.linhas("SELECT id_cliente, id_pedido, pos FROM stream.ordem ORDER BY id_cliente, pos"):
                porc.setdefault(int(cid), []).append(int(pid))
            return {"por_cliente": porc}
        if n == 3:
            ops = {str(k): int(v) for k, v in pg.linhas("SELECT op, n FROM stream.cdc_ops")} if pg.existe_tabela("stream", "cdc_ops") else {}
            estado = {int(k): v for k, v in pg.linhas("SELECT id_cliente, cidade FROM stream.cdc_estado")}
            return {"ops": ops, "estado": estado}
        if n == 4:
            return {"por_minuto": {str(m): int(c) for m, c in pg.linhas("SELECT minuto, pedidos FROM stream.janela")}}
        if n == 5:
            pm = {str(m): int(c) for m, c in pg.linhas("SELECT minuto, pedidos FROM stream.janela_pontual")}
            atr = pg.valor("SELECT total FROM stream.atrasados")
            return {"pontual_por_minuto": pm, "atrasados": atr}
        if n == 6:
            row = pg.linhas("SELECT total, duplicados, lag FROM stream.consumo_firme")
            if not row:
                return None
            t, d, lag = row[0]
            return {"total": t, "duplicados": d, "lag": lag}
        if n == 7:
            antes = [x for (x,) in pg.linhas("SELECT id_pedido FROM stream.replay WHERE fase = 'antes'")]
            depois = [x for (x,) in pg.linhas("SELECT id_pedido FROM stream.replay WHERE fase = 'depois'")]
            return {"antes": antes, "depois": depois}
        if n == 8:
            ids = [x for (x,) in pg.linhas("SELECT id_pedido FROM stream.alertas")]
            lat = pg.valor("SELECT max(latencia_s) FROM stream.alertas")
            return {"alertas": ids, "latencia_max_s": lat}
    except Exception as e:                       # noqa: BLE001
        raise RuntimeError("nao consegui ler o Postgres: %s" % (str(e).splitlines() or [repr(e)])[0][:120])
    return None


# ----------------------------------------------------------------- relatorio
def conferiu(etapa=None, silencioso=True):
    if etapa in (None, "", "todas"):
        return all(conferiu(n, silencioso) for n, _, _, _ in ETAPAS)
    try:
        etapa = int(etapa)
        assert any(e[0] == etapa for e in ETAPAS)
    except (ValueError, AssertionError):
        print("%s nao conheco a etapa '%s'.%s Use um numero de 1 a %d." % (R, etapa, F, len(ETAPAS)))
        return False
    try:
        resultado = ler_resultado(etapa)
        linhas = julgar(etapa, resultado)
    except Exception as e:                       # noqa: BLE001
        linhas = [(False, "a conferencia parou: %s" % (str(e).splitlines() or [repr(e)])[0][:140])]
    falhas = [t for ok, t in linhas if not ok]
    if not silencioso:
        print()
        marca = " (conta na nota)" if etapa in QUE_CONTAM else " (extra)"
        print("%sConferindo a etapa %d%s  %s(%s%s)%s" % (N, etapa, F, C, nome(etapa), marca, F))
        print()
        for ok, t in linhas:
            print("  %s %s" % (V + "OK" + F if ok else R + "XX" + F, t))
        print()
        if falhas:
            print("%sXX %d pendencia(s) na etapa %d.%s Corrija o job e confira de novo." % (R, len(falhas), etapa, F))
            print("   %sRoteiro: %s/README.md%s" % (C, pasta(etapa), F))
        else:
            print("%sOK Etapa %d conferida.%s" % (V, etapa, F))
        print()
    return not falhas


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else "todas"
    return 0 if conferiu(arg, silencioso=False) else 1


if __name__ == "__main__":
    raise SystemExit(main())
