/**
 * Instrumentos de observação do laboratório: contadores, trace, gerador determinístico, mini-benchmark e teste de
 * propriedade. Vêm prontos; o assunto do lab os usa. {@link dev.handson.labkit.instrument.Counters} e {@link
 * dev.handson.labkit.instrument.Tracer} desligados não fazem nada: o algoritmo chama sem testar, e o benchmark
 * passa {@code Counters.OFF} / {@code Tracer.OFF}.
 */
package dev.handson.labkit.instrument;
