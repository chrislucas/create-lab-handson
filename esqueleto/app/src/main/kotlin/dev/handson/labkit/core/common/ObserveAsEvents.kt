package dev.handson.labkit.core.common

import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.rememberUpdatedState
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.withContext

/**
 * Coleta efeitos one-shot (navegação, snackbar) só enquanto a tela está pelo menos STARTED.
 *
 * - repeatOnLifecycle: para de coletar em background; o Channel do ViewModel guarda o efeito.
 * - Dispatchers.Main.immediate: fecha a janela em que o efeito sai do Channel mas a coroutine é
 *   cancelada (ON_STOP) antes de ser despachada para a main thread.
 */
@Composable
fun <T> ObserveAsEvents(
  flow: Flow<T>,
  key1: Any? = null,
  onEvent: (T) -> Unit,
) {
  val lifecycleOwner = LocalLifecycleOwner.current
  val currentOnEvent by rememberUpdatedState(onEvent)
  LaunchedEffect(lifecycleOwner.lifecycle, flow, key1) {
    lifecycleOwner.repeatOnLifecycle(Lifecycle.State.STARTED) {
      withContext(Dispatchers.Main.immediate) {
        flow.collect { currentOnEvent(it) }
      }
    }
  }
}
