-- ==========================================================================
-- O banco da loja da Liga Sudoers (origem e destino do streaming).
-- Roda uma vez, quando o Postgres sobe pela primeira vez.
-- ==========================================================================

-- A loja: a tabela de clientes e a origem do CDC (etapa 3).
CREATE SCHEMA IF NOT EXISTS loja;
CREATE TABLE IF NOT EXISTS loja.clientes (
    id_cliente integer PRIMARY KEY,
    cidade     text NOT NULL
);
-- o Debezium precisa da imagem ANTERIOR da linha para update e delete
ALTER TABLE loja.clientes REPLICA IDENTITY FULL;

-- Onde os seus jobs de streaming gravam o RESULTADO. A conferencia le daqui.
-- As tabelas sao criadas pelos proprios jobs (cada etapa cria a sua), para
-- que nenhuma etapa passe so por subir o ambiente.
CREATE SCHEMA IF NOT EXISTS stream;

-- Onde os chamados do dia a dia criam o problema (isolado do resto).
CREATE SCHEMA IF NOT EXISTS chamados;

GRANT ALL ON SCHEMA loja, stream, chamados TO sudoers;
