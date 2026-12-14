package dev.handson.labkit.web

import androidx.compose.ui.ExperimentalComposeUiApi
import androidx.compose.ui.window.ComposeViewport
import dev.handson.labkit.ui.App

/** Casca Web: a App() do :shared ocupando a página. */
@OptIn(ExperimentalComposeUiApi::class)
fun main() {
  ComposeViewport { App() }
}
