// Package instrument tem os instrumentos de observação do laboratório: contadores, trace, gerador
// determinístico, mini-benchmark e teste de propriedade. Vêm prontos; o assunto do lab os usa.
//
// Contadores e Tracer aceitam ponteiro nil (não fazem nada): o código do algoritmo chama sem testar,
// e o benchmark passa nil para medir sem o custo do instrumento.
package instrument
