**Dica 3: como resolver.** Troque `ORDEM` para `escreve_primeiro`: grava o lote e
so entao confirma o offset. Se cair antes do commit, ao retomar o job reprocessa
aquele lote; como a gravacao usa `INSERT ... ON CONFLICT DO NOTHING` (idempotente
pelo id_pedido), a reentrega nao duplica. Resultado: os 600, cada um uma vez. Nao
mexa em `chamados.fluxo_s2` nem em `chamados.falha_s2`.
