package dev.handson.labkit.core.ui

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp

/** Painel de log compartilhado pelos labs (mais recente no topo). */
@Composable
fun LogPanel(lines: List<String>, modifier: Modifier = Modifier, title: String = "Log") {
  Card(modifier.fillMaxWidth()) {
    Column(Modifier.padding(12.dp)) {
      Text(title, style = MaterialTheme.typography.titleSmall)
      if (lines.isEmpty()) {
        Text("(vazio)", style = MaterialTheme.typography.bodySmall)
      }
      lines.asReversed().forEach { line ->
        Text(line, style = MaterialTheme.typography.bodySmall, fontFamily = FontFamily.Monospace)
      }
    }
  }
}
