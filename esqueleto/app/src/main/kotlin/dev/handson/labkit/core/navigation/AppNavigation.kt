package dev.handson.labkit.core.navigation

import androidx.compose.runtime.Composable
import androidx.lifecycle.viewmodel.navigation3.rememberViewModelStoreNavEntryDecorator
import androidx.navigation3.runtime.entryProvider
import androidx.navigation3.runtime.rememberNavBackStack
import androidx.navigation3.runtime.rememberSaveableStateHolderNavEntryDecorator
import androidx.navigation3.ui.NavDisplay
import dev.handson.labkit.core.ui.LabPlaceholder
import dev.handson.labkit.feature.home.presentation.screen.HomeScreen

@Composable
fun AppNavigation() {
  // O back stack é só uma lista observável de chaves. Você é dono dele.
  val backStack = rememberNavBackStack(HomeDestination)
  val back: () -> Unit = { backStack.removeLastOrNull() }

  NavDisplay(
    backStack = backStack,
    onBack = back,
    entryDecorators = listOf(
      rememberSaveableStateHolderNavEntryDecorator(), // rememberSaveable por entrada
      rememberViewModelStoreNavEntryDecorator(),      // ViewModel por entrada (limpo ao sair da pilha)
    ),
    entryProvider = entryProvider {
      entry<HomeDestination> { HomeScreen(onEntryClick = { backStack.add(it) }) }
      // Cada passo do GUIA troca um placeholder pela Route da feature.
      entry<Lab1Destination> { LabPlaceholder("Lab 1", guideStep = 1, onBack = back) }
      entry<Lab2Destination> { LabPlaceholder("Lab 2", guideStep = 2, onBack = back) }
    },
  )
}
