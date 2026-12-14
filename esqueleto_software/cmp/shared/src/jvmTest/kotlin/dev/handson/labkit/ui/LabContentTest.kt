package dev.handson.labkit.ui

import androidx.compose.ui.test.ExperimentalTestApi
import androidx.compose.ui.test.assertIsSelected
import androidx.compose.ui.test.assertTextContains
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.v2.runComposeUiTest
import kotlin.test.Test

/** Teste de UI no Desktop (JVM): rápido e sem emulador. A tela inteira, com o ViewModel e os experimentos reais. */
@OptIn(ExperimentalTestApi::class)
class LabContentTest {
  @Test
  fun givenTheApp_whenRunningInstruments_thenShowsCountersAndOk() = runComposeUiTest {
    setContent { App() }
    onNodeWithTag("experiment:instrumentos").performClick().assertIsSelected()
    onNodeWithTag("run").performClick()
    waitUntil(timeoutMillis = 10_000) { onAllNodesWithText("✔ ok").fetchSemanticsNodes().isNotEmpty() }
    onNodeWithTag("output").assertTextContains("comparisons", substring = true)
  }

  @Test
  fun givenThePlaceholder_whenRunning_thenShowsPending() = runComposeUiTest {
    setContent { App() }
    onNodeWithTag("experiment:exemplo").performClick()
    onNodeWithTag("run").performClick()
    waitUntil(timeoutMillis = 10_000) { onAllNodesWithText("⏳ pendente").fetchSemanticsNodes().isNotEmpty() }
    onNodeWithTag("output").assertTextContains("passo 1", substring = true)
  }
}
