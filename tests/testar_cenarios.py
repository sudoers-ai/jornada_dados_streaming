# -*- coding: utf-8 -*-
"""
Testa os chamados do dia a dia (cenarios/), do jeito que o aluno faria.
Ferramenta de quem MANTEM o repositorio:

    make testar-cenarios            abre, reprova, pede as dicas e desfaz cada chamado
    make testar-cenarios s=PASTA    e roda PASTA/<c>.py (solucao) e PASTA/<c>.errada*.py

Falha se um chamado nao abre, se a conferencia passa sem resolver, se a solucao
nao passa, se uma solucao ERRADA passa, se algo fora do schema chamados muda, ou
se o desfazer deixa sobra. O estado do aluno e guardado e devolvido no fim.
"""
import contextlib
import glob
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from liga import cenarios                          # noqa: E402
from liga.comum import C, F, R, V                  # noqa: E402
from liga.pg import conexao                        # noqa: E402

ANSI = re.compile(r"\x1b\[[0-9;]*m")


def rodar(*args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        codigo = cenarios.main(list(args))
    linhas = [l.strip() for l in ANSI.sub("", buf.getvalue()).splitlines() if l.strip()]
    return codigo, (linhas[-1] if linhas else "")


def tabelas(dentro):
    con = conexao()
    try:
        cur = con.cursor()
        cur.execute("SELECT table_schema || '.' || table_name FROM information_schema.tables "
                    "WHERE table_schema NOT IN ('pg_catalog', 'information_schema') "
                    "AND (table_schema = 'chamados') = %s ORDER BY 1", (dentro,))
        return [x[0] for x in cur.fetchall()]
    finally:
        con.close()


def aplicar(caminho, c):
    destino = os.path.join(cenarios.TRABALHO, c + ".py")
    os.makedirs(cenarios.TRABALHO, exist_ok=True)
    shutil.copyfile(caminho, destino)
    p = subprocess.run([sys.executable, "-c",
                        "import runpy; runpy.run_path(%r, run_name='__main__')" % destino],
                       cwd=RAIZ, capture_output=True, text=True)
    return p.returncode, (p.stderr.strip().splitlines() or [""])[-1]


def main():
    solucoes = sys.argv[sys.argv.index("--solucoes") + 1] if "--solucoes" in sys.argv else None
    guarda = tempfile.mkdtemp()
    for nome in (".cenarios.json", "chamados"):
        origem = os.path.join(RAIZ, nome)
        if os.path.isdir(origem):
            shutil.copytree(origem, os.path.join(guarda, nome))
        elif os.path.isfile(origem):
            shutil.copy2(origem, guarda)

    erros = []

    def falhou(c, texto):
        erros.append("%s: %s" % (c, texto))
        print("  %sXX %s: %s%s" % (R, c, texto, F))

    tem = cenarios.existentes()
    try:
        rodar("abrir", "0")
        fora_antes = tabelas(False)
        if not tem:
            falhou("-", "nenhum chamado em cenarios/")
        for c in tem:
            texto = cenarios.ler(c, "chamado.md")
            if not re.search(r"^\*\*De:\*\*", texto, re.M) or not texto.startswith("# "):
                falhou(c, "chamado.md sem '# Titulo' ou sem '**De:**'")
            for arq in ("dica1.md", "dica2.md", "dica3.md", "cenario.py"):
                if not os.path.isfile(os.path.join(cenarios.PASTA, c, arq)):
                    falhou(c, "falta cenarios/%s/%s" % (c, arq))
            cod, _ = rodar("conferir", c)
            if cod == 0:
                falhou(c, "a conferencia passou com o chamado fechado")
            cod, ultima = rodar("abrir", c)
            if cod != 0:
                falhou(c, "nao abriu: " + ultima)
                continue
            cod, ultima = rodar("conferir", c)
            if cod == 0 or not ultima.startswith("XX"):
                falhou(c, "a conferencia passou sem resolver")
            else:
                print("  %sOK%s %s reprova o problema: %s%s%s" % (V, F, c, C, ultima, F))
            for n in range(1, 4):
                if rodar("dica", c)[0] != 0:
                    falhou(c, "make dica falhou na dica %d" % n)
            if solucoes:
                sol = os.path.join(RAIZ, solucoes, c + ".py")
                if not os.path.isfile(sol):
                    falhou(c, "sem solucao em %s" % sol)
                else:
                    cod, erro = aplicar(sol, c)
                    if cod != 0:
                        falhou(c, "a solucao deu erro: " + erro)
                    else:
                        cod, ultima = rodar("conferir", c)
                        if cod != 0:
                            falhou(c, "a solucao nao passou: " + ultima)
                        else:
                            print("  %sOK%s %s aprova a solucao" % (V, F, c))
                # as respostas ERRADAS tem que reprovar
                for errada in sorted(glob.glob(os.path.join(RAIZ, solucoes, c + ".errada*.py"))):
                    rodar("abrir", c)       # reabre para restaurar o problema
                    cod, erro = aplicar(errada, c)
                    cod2, ultima = rodar("conferir", c)
                    if cod2 == 0:
                        falhou(c, "a resposta errada %s passou" % os.path.basename(errada))
                    else:
                        print("  %sOK%s %s reprova a errada %s" % (V, F, c, os.path.basename(errada)))
                    modulo = cenarios.modulo(c)
                    modulo.abrir()          # recria a entrada limpa para o proximo
        rodar("abrir", "0")
        sobra = tabelas(True)
        if sobra:
            falhou("c=0", "o desfazer deixou: " + ", ".join(sobra))
        if tabelas(False) != fora_antes:
            falhou("-", "algo fora do schema chamados mudou")
    finally:
        rodar("abrir", "0")
        for nome in (".cenarios.json", "chamados"):
            alvo = os.path.join(RAIZ, nome)
            if os.path.isdir(alvo):
                shutil.rmtree(alvo)
            elif os.path.isfile(alvo):
                os.remove(alvo)
            salvo = os.path.join(guarda, nome)
            if os.path.isdir(salvo):
                shutil.copytree(salvo, alvo)
            elif os.path.isfile(salvo):
                shutil.copy2(salvo, alvo)
        shutil.rmtree(guarda, ignore_errors=True)

    print()
    if erros:
        print("%sXX %d problema(s) nos chamados.%s" % (R, len(erros), F))
        return 1
    print("%sOK %d chamado(s) testados%s.%s" % (V, len(tem), " com as solucoes" if solucoes else "", F))
    return 0


if __name__ == "__main__":
    sys.exit(main())
