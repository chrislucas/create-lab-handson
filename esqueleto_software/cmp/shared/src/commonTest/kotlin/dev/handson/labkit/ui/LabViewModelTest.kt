package dev.handson.labkit.ui

import dev.handson.labkit.lab.Exit
import dev.handson.labkit.lab.Experiment
import dev.handson.labkit.lab.Registry
import dev.handson.labkit.lab.pending
import dev.handson.labkit.lab.println
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.test.StandardTestDispatcher
import kotlinx.coroutines.test.TestScope
import kotlinx.coroutines.test.advanceUntilIdle
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.test.setMain
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertTrue

/** Roda em todos os alvos (JVM, Android host, iOS, Wasm): a regra da tela é código comum. */
@OptIn(ExperimentalCoroutinesApi::class)
class LabViewModelTest {
  private val registry = Registry(
    Experiment("sorteio", 0, "sorteia") { env ->
      env.tracer.event(0) { "draw" }
      env.out.println("n=${env.rng.nextInt(100)}")
    },
    Experiment("todo", 2, "placeholder") { pending(2) },
  )

  private fun test(body: suspend TestScope.(LabViewModel) -> Unit) = runTest {
    val dispatcher = StandardTestDispatcher(testScheduler)
    Dispatchers.setMain(dispatcher)
    try {
      body(LabViewModel(registry, worker = dispatcher))
    } finally {
      Dispatchers.resetMain()
    }
  }

  @Test
  fun givenSeedAndTrace_whenRun_thenShowsTheCliOutput() = test { vm ->
    assertEquals("sorteio", vm.state.value.selected)
    vm.onEvent(LabEvent.SeedChanged("7x")) // só dígitos
    vm.onEvent(LabEvent.TraceChanged(true))
    vm.onEvent(LabEvent.Run)
    assertTrue(vm.state.value.running)
    advanceUntilIdle()
    val s = vm.state.value
    assertFalse(s.running)
    assertEquals(Exit.OK, s.exitCode, s.output)
    assertTrue("seed=7" in s.output && "n=87" in s.output && "── trace" in s.output, s.output)
  }

  @Test
  fun givenPlaceholder_whenRun_thenExitIsPending() = test { vm ->
    vm.onEvent(LabEvent.Select("todo"))
    vm.onEvent(LabEvent.Run)
    advanceUntilIdle()
    assertEquals(Exit.PENDING, vm.state.value.exitCode)
    assertTrue("passo 2" in vm.state.value.output, vm.state.value.output)
  }
}
