**Dica 2: o que esta errado.** A tolerancia esta em 0: a janela fecha na hora e
descarta QUALQUER pedido que não chegou no mesmo segundo do evento. Como quase
todo pedido demora alguns segundos, quase todos caem no balde de "atrasados" e
somem da contagem. A tolerancia (a watermark da etapa 5) existe justamente para
esperar os pedidos que chegam com um pequeno atraso.
