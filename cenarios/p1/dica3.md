**Dica 3: como resolver.** Cada relatorio precisa do seu PROPRIO grupo de consumo.
No `GRUPO`, de a cada relatorio um `group.id` diferente (por exemplo, `"painel"` e
`"diretoria"`). Grupos diferentes leem o mesmo topico de forma independente: cada
um recebe as tres particoes e conta os 600 pedidos. Não apague nem mexa em
`chamados.particoes`.
