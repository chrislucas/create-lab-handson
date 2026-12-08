package dev.handson.labkit.core.ui

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable

/** Tela provisória de um lab que você ainda não implementou. Some quando o passo do GUIA trocar a entrada. */
@Composable
fun LabPlaceholder(title: String, guideStep: Int, onBack: () -> Unit) {
  LabScaffold(title = title, onBack = onBack) {
    Text("Este lab ainda não existe.", style = MaterialTheme.typography.titleMedium)
    Text("Implemente no passo $guideStep do GUIA.md e troque esta entrada em core/navigation/AppNavigation.kt.")
  }
}
