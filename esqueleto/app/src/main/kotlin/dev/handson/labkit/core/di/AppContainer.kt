package dev.handson.labkit.core.di

import android.content.Context
import androidx.compose.runtime.staticCompositionLocalOf
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob

/**
 * Injeção de dependência MANUAL (padrão do kit enquanto o grafo é pequeno).
 * - `val x by lazy { … }` = singleton do app;  `fun newX() = …` = factory.
 * - Guarde só o applicationContext (nunca uma Activity).
 * - ViewModels recebem dependências pelo construtor; a Route as tira daqui com
 *   `viewModel { XViewModel(container.algo) }`.
 *
 * Os passos do GUIA.md acrescentam aqui as dependências de cada lab.
 */
class AppContainer(context: Context? = null) {
  /** Contexto da aplicação (null nos testes JVM). */
  val appContext: Context? = context?.applicationContext

  /** Vive tanto quanto o processo. SupervisorJob: a falha de um filho não derruba os outros. */
  val applicationScope: CoroutineScope = CoroutineScope(SupervisorJob() + Dispatchers.Default)
}

/** Acesso ao container nas Routes, sem passar parâmetro por toda a árvore. Só a Route lê isto. */
val LocalAppContainer = staticCompositionLocalOf<AppContainer> {
  error("AppContainer não foi fornecido. Envolva o conteúdo com CompositionLocalProvider.")
}
