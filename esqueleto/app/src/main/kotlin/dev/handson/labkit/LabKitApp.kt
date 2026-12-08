package dev.handson.labkit

import android.app.Application
import dev.handson.labkit.core.di.AppContainer

class LabKitApp : Application() {
  /**
   * DI manual: um único container vive enquanto o processo viver.
   * Se o lab usar Koin, troque por `startKoin { androidContext(this@LabKitApp); modules(appModules) }`
   * e apague AppContainer/LocalAppContainer (veja create-lab-handson/ARQUITETURA.md §6).
   */
  lateinit var container: AppContainer
    private set

  override fun onCreate() {
    super.onCreate()
    container = AppContainer(this)
  }
}
