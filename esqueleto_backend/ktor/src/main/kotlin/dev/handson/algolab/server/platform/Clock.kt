package dev.handson.algolab.server.platform

import java.util.concurrent.atomic.AtomicLong

/** O tempo do servidor é uma dependência: TTL, locks e expiração são testados com o relógio manual. */
fun interface Clock {
  fun nowMs(): Long
}

object SystemClock : Clock {
  override fun nowMs(): Long = System.currentTimeMillis()
}

/** Instrumento: relógio que só anda quando mandam (testes e POST /debug/clock/advance). */
class ManualClock(startMs: Long = 1_800_000_000_000) : Clock {
  private val now = AtomicLong(startMs)

  override fun nowMs(): Long = now.get()

  fun advance(ms: Long): Long = now.addAndGet(ms)
}
