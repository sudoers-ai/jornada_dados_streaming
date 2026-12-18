**Dica 3: como resolver.** Ignore `chamados.alertas_estado` na hora de montar o
resultado: calcule os alertas da regra corrigida (`alertas_fraude`) sobre TODO o
historico (`carregar_eventos()`) e grave so eles em `chamados.alertas_s1`,
substituindo a tabela. O estado antigo fica onde esta, apenas como registro. O
numero vai cair: e so o que a regra certa pega.
