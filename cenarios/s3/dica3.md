**Dica 3: como resolver.** Aplique os eventos na ordem do log: troque `ORDENAR_POR`
para `lsn`. Assim cada cliente termina com a cidade do evento de maior `lsn`, os
`DELETE` ficam por ultimo onde devem, e as reentregas (mesmo `lsn`) nao mudam o
resultado, porque aplicar duas vezes a mesma mudanca da no mesmo. Nao mexa em
`chamados.cdc_log_s3`.
