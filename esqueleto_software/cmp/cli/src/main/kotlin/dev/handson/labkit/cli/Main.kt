package dev.handson.labkit.cli

import dev.handson.labkit.experiments.registry
import dev.handson.labkit.lab.runCli
import kotlin.system.exitProcess

/** Comando lab: lista e roda os experimentos do laboratório (o lab em si está no módulo :core). */
fun main(args: Array<String>) {
  val code = runCli(args.toList(), { print(it) }, { System.err.print(it) }, registry())
  System.out.flush()
  exitProcess(code)
}
