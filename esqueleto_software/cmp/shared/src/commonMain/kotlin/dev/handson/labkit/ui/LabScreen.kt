package dev.handson.labkit.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeContentPadding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import dev.handson.labkit.experiments.registry
import dev.handson.labkit.lab.Exit
import dev.handson.labkit.lab.Registry
import dev.handson.labkit.lab.TITLE
import dev.handson.labkit.lab.status

/** Raiz comum: Android, iOS, Desktop e Web chamam só isto. */
@Composable
fun App(registry: Registry = registry()) {
  MaterialTheme {
    Surface(Modifier.fillMaxSize()) {
      val vm = viewModel { LabViewModel(registry) }
      val state by vm.state.collectAsStateWithLifecycle()
      LabContent(state, vm::onEvent)
    }
  }
}

/** A tela sem ViewModel: recebe o estado e devolve eventos (testável e com preview). */
@Composable
fun LabContent(state: LabState, onEvent: (LabEvent) -> Unit, modifier: Modifier = Modifier) {
  Column(
    modifier.fillMaxSize().safeContentPadding().padding(16.dp),
    verticalArrangement = Arrangement.spacedBy(12.dp),
  ) {
    Text(TITLE, style = MaterialTheme.typography.headlineSmall)
    Row(
      Modifier.fillMaxWidth(),
      verticalAlignment = Alignment.CenterVertically,
      horizontalArrangement = Arrangement.spacedBy(12.dp),
    ) {
      OutlinedTextField(
        value = state.seed,
        onValueChange = { onEvent(LabEvent.SeedChanged(it)) },
        label = { Text("seed") },
        singleLine = true,
        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
        modifier = Modifier.weight(1f).testTag("seed"),
      )
      Text("trace")
      Switch(state.trace, { onEvent(LabEvent.TraceChanged(it)) }, Modifier.testTag("trace"))
      Button({ onEvent(LabEvent.Run) }, Modifier.testTag("run"), enabled = state.selected != null && !state.running) {
        Text(if (state.running) "rodando…" else "Rodar")
      }
    }
    LazyColumn(Modifier.fillMaxWidth().weight(1f)) {
      items(state.experiments, key = { it.name }) { e ->
        val selected = e.name == state.selected
        Row(
          Modifier
            .fillMaxWidth()
            .background(if (selected) MaterialTheme.colorScheme.secondaryContainer else Color.Transparent)
            .selectable(selected, role = Role.RadioButton) { onEvent(LabEvent.Select(e.name)) }
            .padding(horizontal = 12.dp, vertical = 8.dp)
            .testTag("experiment:${e.name}"),
          verticalAlignment = Alignment.CenterVertically,
        ) {
          Column(Modifier.weight(1f)) {
            Text(e.name, style = MaterialTheme.typography.titleMedium)
            Text(e.description, style = MaterialTheme.typography.bodySmall)
          }
          Text(e.status, style = MaterialTheme.typography.labelMedium)
        }
      }
    }
    HorizontalDivider()
    val status = when (state.exitCode) {
      null -> ""
      Exit.OK -> "✔ ok"
      Exit.PENDING -> "⏳ pendente"
      else -> "✘ saída ${state.exitCode}"
    }
    Text(status, Modifier.testTag("status"))
    Text(
      state.output,
      fontFamily = FontFamily.Monospace,
      style = MaterialTheme.typography.bodySmall,
      modifier = Modifier
        .fillMaxWidth()
        .weight(1f)
        .verticalScroll(rememberScrollState())
        .horizontalScroll(rememberScrollState())
        .testTag("output"),
    )
  }
}

@Preview
@Composable
private fun LabContentPreview() {
  val items = registry().all.map { ExperimentItem(it.name, it.status, it.description) }
  val state = LabState(items, output = "▶ instrumentos (seed=42)\n✔ 1.234ms", exitCode = Exit.OK)
  MaterialTheme { LabContent(state, {}) }
}
