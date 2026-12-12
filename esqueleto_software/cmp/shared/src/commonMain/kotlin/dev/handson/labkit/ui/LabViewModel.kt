package dev.handson.labkit.ui

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dev.handson.labkit.lab.BufferOut
import dev.handson.labkit.lab.Registry
import dev.handson.labkit.lab.runCli
import dev.handson.labkit.lab.status
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

/** Uma linha da lista de experimentos. */
data class ExperimentItem(val name: String, val status: String, val description: String)

/** Estado da tela (imutável; a tela só desenha). [exitCode] segue os códigos da CLI (Exit). */
data class LabState(
  val experiments: List<ExperimentItem>,
  val selected: String? = experiments.firstOrNull()?.name,
  val seed: String = "42",
  val trace: Boolean = false,
  val running: Boolean = false,
  val output: String = "",
  val exitCode: Int? = null,
)

/** Intenções do usuário (MVI): a tela só emite eventos. */
sealed interface LabEvent {
  data class Select(val name: String) : LabEvent

  data class SeedChanged(val seed: String) : LabEvent

  data class TraceChanged(val enabled: Boolean) : LabEvent

  data object Run : LabEvent
}

/**
 * Roda os experimentos do :core pela mesma [runCli] do comando lab: a tela mostra o mesmo texto que o terminal.
 * O experimento roda em [worker] (Dispatchers.Default; na Web, a única thread). Visualizações próprias de um
 * experimento (tabuleiro, matriz, grafo) entram no passo do GUIA que as cria, lendo um estado do :core, nunca texto.
 */
class LabViewModel(
  private val registry: Registry,
  private val worker: CoroutineDispatcher = Dispatchers.Default,
) : ViewModel() {
  private val _state =
    MutableStateFlow(LabState(registry.all.map { ExperimentItem(it.name, it.status, it.description) }))
  val state: StateFlow<LabState> = _state.asStateFlow()

  fun onEvent(event: LabEvent) {
    when (event) {
      is LabEvent.Select -> _state.update { it.copy(selected = event.name) }
      is LabEvent.SeedChanged -> _state.update { it.copy(seed = event.seed.filter(Char::isDigit)) }
      is LabEvent.TraceChanged -> _state.update { it.copy(trace = event.enabled) }
      LabEvent.Run -> run()
    }
  }

  private fun run() {
    val s = _state.value
    val name = s.selected ?: return
    if (s.running) return
    val args = buildList {
      add(name)
      add("--seed")
      add(s.seed.ifBlank { "42" })
      if (s.trace) add("--trace")
    }
    _state.update { it.copy(running = true, output = "", exitCode = null) }
    viewModelScope.launch {
      val out = BufferOut()
      val code = withContext(worker) { runCli(args, out, out, registry) }
      _state.update { it.copy(running = false, output = out.toString(), exitCode = code) }
    }
  }
}
