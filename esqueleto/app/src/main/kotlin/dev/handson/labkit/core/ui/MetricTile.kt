package dev.handson.labkit.core.ui

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.widthIn
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp

/** Um número com rótulo. `alert = true` pinta de vermelho (ex.: itens perdidos > 0). */
@Composable
fun MetricTile(label: String, value: String, modifier: Modifier = Modifier, alert: Boolean = false) {
  val container = if (alert) MaterialTheme.colorScheme.errorContainer else MaterialTheme.colorScheme.surfaceVariant
  val content = if (alert) MaterialTheme.colorScheme.onErrorContainer else Color.Unspecified
  Card(modifier.widthIn(min = 96.dp), colors = CardDefaults.cardColors(containerColor = container)) {
    Column(Modifier.padding(horizontal = 12.dp, vertical = 8.dp)) {
      Text(value, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold, color = content)
      Text(label, style = MaterialTheme.typography.labelSmall, color = content)
    }
  }
}
