package dev.handson.labkit.desktop

import androidx.compose.ui.window.Window
import androidx.compose.ui.window.application
import dev.handson.labkit.lab.TITLE
import dev.handson.labkit.ui.App

/** Casca Desktop: uma janela com a App() do :shared. */
fun main() = application {
  Window(onCloseRequest = ::exitApplication, title = TITLE) { App() }
}
