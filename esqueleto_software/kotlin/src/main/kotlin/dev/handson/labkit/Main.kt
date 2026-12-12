package dev.handson.labkit

import dev.handson.labkit.experiments.registry
import dev.handson.labkit.lab.runCli
import kotlin.system.exitProcess

/** Comando lab: lista e roda os experimentos do laboratório. */
fun main(args: Array<String>) {
  exitProcess(runCli(args.toList(), System.out, System.err, registry()))
}
