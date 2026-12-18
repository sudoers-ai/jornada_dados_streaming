# -*- coding: utf-8 -*-
"""
Atalhos para falar com o Kafka (confluent-kafka), usados pelos seus jobs e
pelos jobs de referencia. Nada de magico: sao poucas linhas em volta do
cliente oficial. O endereco do broker vem do ambiente (KAFKA_BOOTSTRAP).

    from liga import kafka_util as k
    eventos = k.carregar_eventos()           # os 600 eventos canonicos
    k.criar_topico("pedidos", particoes=3)
    p = k.produtor()
    for e in eventos:
        p.produce("pedidos", key=str(e["id_cliente"]), value=k.dumps(e))
    p.flush()
    for valor in k.consumir("pedidos", grupo="contagem"):
        ...
"""
import json
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def bootstrap():
    return os.getenv("KAFKA_BOOTSTRAP", "localhost:9620")


def dumps(obj):
    return json.dumps(obj, ensure_ascii=False).encode("utf-8")


def loads(b):
    return json.loads(b.decode("utf-8") if isinstance(b, (bytes, bytearray)) else b)


def carregar_eventos():
    """Le dados/eventos.jsonl (gerado por make carregar). Lista de dicts, na ordem do log."""
    caminho = os.path.join(RAIZ, "dados", "eventos.jsonl")
    if not os.path.isfile(caminho):
        raise RuntimeError("dados/eventos.jsonl nao existe. Rode no terminal: make carregar")
    with open(caminho, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def admin():
    from confluent_kafka.admin import AdminClient
    return AdminClient({"bootstrap.servers": bootstrap()})


def criar_topico(nome, particoes=1, limpar=False):
    """Cria o topico (idempotente). Com limpar=True, apaga antes (comeca do zero)."""
    from confluent_kafka.admin import NewTopic
    a = admin()
    if limpar:
        apagar_topico(nome)
    fs = a.create_topics([NewTopic(nome, num_partitions=particoes, replication_factor=1)])
    for _, f in fs.items():
        try:
            f.result()
        except Exception as e:                     # noqa: BLE001
            if "already exists" not in str(e):
                raise
    return nome


def apagar_topico(nome):
    import time
    a = admin()
    fs = a.delete_topics([nome], operation_timeout=30)
    for _, f in fs.items():
        try:
            f.result()
        except Exception:                          # noqa: BLE001
            pass
    time.sleep(1)


def topicos():
    return sorted(admin().list_topics(timeout=10).topics)


def produtor():
    from confluent_kafka import Producer
    return Producer({"bootstrap.servers": bootstrap(), "acks": "all", "enable.idempotence": True})


def consumidor(grupo, offset="earliest", auto_commit=False):
    from confluent_kafka import Consumer
    return Consumer({"bootstrap.servers": bootstrap(), "group.id": grupo,
                     "auto.offset.reset": offset, "enable.auto.commit": auto_commit})


def consumir(topico, grupo, limite=None, espera_vazio_s=10, offset="earliest"):
    """Consome o topico ate nao vir nada por espera_vazio_s segundos (ou ate o limite).

    Devolve a lista de valores (ja decodificados de JSON), na ordem em que chegaram.
    """
    import time
    c = consumidor(grupo, offset=offset)
    c.subscribe([topico])
    saida, ultimo = [], time.time()
    try:
        while True:
            msg = c.poll(1.0)
            if msg is None:
                if time.time() - ultimo > espera_vazio_s:
                    break
                continue
            if msg.error():
                continue
            saida.append(loads(msg.value()))
            ultimo = time.time()
            if limite and len(saida) >= limite:
                break
    finally:
        c.close()
    return saida
