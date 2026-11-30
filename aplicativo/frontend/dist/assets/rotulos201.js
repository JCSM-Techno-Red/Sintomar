export const inicial = texto => texto.replace(/^\p{Ll}/u, letra => letra.toLocaleUpperCase("pt-BR"));
