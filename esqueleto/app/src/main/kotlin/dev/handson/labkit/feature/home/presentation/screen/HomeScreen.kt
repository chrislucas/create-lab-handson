package dev.handson.labkit.feature.home.presentation.screen

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.ListItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.tooling.preview.Preview
import androidx.navigation3.runtime.NavKey
import dev.handson.labkit.core.designsystem.AppTheme
import dev.handson.labkit.core.navigation.Lab1Destination
import dev.handson.labkit.core.navigation.Lab2Destination

private data class Entry(val title: String, val description: String, val destination: NavKey)

// Uma entrada por lab: título, o que ele demonstra e a chave de navegação.
private val entries = listOf(
  Entry("1. Lab 1", "O que este lab demonstra (troque pelo plano do GUIA.md)", Lab1Destination),
  Entry("2. Lab 2", "O que este lab demonstra (troque pelo plano do GUIA.md)", Lab2Destination),
)

/** A Home não tem ViewModel: o clique navega direto, sem lógica. */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun HomeScreen(onEntryClick: (NavKey) -> Unit, modifier: Modifier = Modifier) {
  Scaffold(modifier, topBar = { TopAppBar(title = { Text("Lab Kit") }) }) { padding ->
    LazyColumn(Modifier.padding(padding).fillMaxSize()) {
      items(entries) { entry ->
        ListItem(
          modifier = Modifier.clickable { onEntryClick(entry.destination) },
          supportingContent = { Text(entry.description) },
        ) {
          Text(entry.title)
        }
        HorizontalDivider()
      }
    }
  }
}

@Preview(showBackground = true)
@Composable
private fun HomeScreenPreview() {
  AppTheme(dynamicColor = false) { HomeScreen(onEntryClick = {}) }
}
