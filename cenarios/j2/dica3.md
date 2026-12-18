**Dica 3: como resolver.** O painel precisa reprocessar o fluxo **desde o inicio**
(o equivalente a `earliest`). Conte todos os eventos, não so `eventos[inicio:]`. Não
apague nem mexa no `chamados.offset_salvo`: o conserto e no jeito de ler, não no offset.
