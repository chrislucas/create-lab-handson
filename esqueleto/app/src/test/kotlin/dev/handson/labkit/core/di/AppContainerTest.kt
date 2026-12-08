package dev.handson.labkit.core.di

import kotlinx.coroutines.CoroutineExceptionHandler
import kotlinx.coroutines.async
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Teste de fumaça do esqueleto. Existe também porque o Gradle 9 falha o testDebugUnitTest
 * quando há fontes de teste sem nenhum @Test.
 */
class AppContainerTest {

  @Test
  fun `falha de um filho nao cancela o applicationScope`() = runBlocking {
    val container = AppContainer()
    val ignore = CoroutineExceptionHandler { _, _ -> }

    container.applicationScope.launch(ignore) { error("boom") }.join()

    assertTrue(container.applicationScope.isActive)
    assertEquals(42, container.applicationScope.async { 42 }.await())
  }
}
