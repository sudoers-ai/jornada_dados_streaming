# -*- coding: utf-8 -*-
"""
Confere que os ecos do Makefile mostram ao aluno o endereco REAL do Kafka
Connect, e nao um "http://localhost:$" por escape de $ errado no Makefile. Roda
sem Docker: 'make -n' revela a linha que cada receita mandaria ao shell, e esta
linha e entao RODADA pelo proprio shell para ver o texto final que o aluno le.

    python tests/test_eco_endereco.py   (ou pytest)
"""
import os
import re
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def porta_do_curso():
    """A porta que o curso usa, lida de .env.example (o padrao do compose)."""
    with open(os.path.join(RAIZ, ".env.example"), encoding="utf-8") as fh:
        m = re.search(r"^PORTA_CONNECT=(\d+)", fh.read(), re.M)
    assert m, ".env.example precisa definir PORTA_CONNECT"
    return m.group(1)


def enderecos_ecoados(alvo):
    """O texto final que 'make <alvo>' mostraria: 'make -n' da a linha, e o
    shell a executa (sem PORTA_CONNECT no ambiente, cai no padrao do curso)."""
    seco = subprocess.run(
        ["make", "-n", alvo], cwd=RAIZ,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    ).stdout.decode("utf-8", "replace")
    ambiente = {k: v for k, v in os.environ.items() if k != "PORTA_CONNECT"}
    achados = []
    for linha in seco.splitlines():
        if "http://localhost" not in linha:
            continue
        saida = subprocess.run(
            ["bash", "-c", linha], cwd=RAIZ, env=ambiente,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        ).stdout.decode("utf-8", "replace")
        achados += re.findall(r"http://localhost:\S+", saida)
    return achados


def test_ecos_mostram_o_endereco_real():
    porta = porta_do_curso()
    esperado = "http://localhost:%s/connectors" % porta
    for alvo in ("cdc",):
        achados = enderecos_ecoados(alvo)
        assert achados, "make %s nao ecoa nenhum endereco" % alvo
        for end in achados:
            assert "$" not in end, (
                "make %s ecoa %r (escape de $ errado no Makefile)" % (alvo, end))
            assert end == esperado, (
                "make %s ecoa %r, esperado %r (o README manda abrir essa porta)"
                % (alvo, end, esperado))


if __name__ == "__main__":
    try:
        test_ecos_mostram_o_endereco_real()
    except AssertionError as e:
        print("\033[91m❌\033[0m", e)
        sys.exit(1)
    print("\033[92m✅ Ecos do Makefile mostram o endereco real.\033[0m")
