import org.jetbrains.kotlin.gradle.ExperimentalWasmDsl

plugins {
  alias(libs.plugins.kotlin.multiplatform)
  alias(libs.plugins.android.kmp.library)
  alias(libs.plugins.compose.multiplatform)
  alias(libs.plugins.compose.compiler)
  // Prints das telas (jvmTest): make prints grava em shared/src/jvmTest/screenshots; make prints-verificar
  // falha se uma tela mudou; ./gradlew :shared:compareRoborazziJvm gera o diff em shared/build/outputs/roborazzi.
  alias(libs.plugins.roborazzi)
}

kotlin {
  jvmToolchain(21)
  compilerOptions { allWarningsAsErrors = true }

  jvm() // Desktop: também é onde rodam os testes de UI (rápidos, sem emulador)
  android {
    namespace = "dev.handson.labkit.shared"
    compileSdk {
      version = release(libs.versions.android.compileSdk.get().toInt()) {
        minorApiLevel = libs.versions.android.compileSdkMinor.get().toInt()
      }
    }
    minSdk = libs.versions.android.minSdk.get().toInt()
    withHostTest {}
  }
  listOf(iosArm64(), iosSimulatorArm64()).forEach { iosTarget ->
    iosTarget.binaries.framework {
      baseName = "Shared" // import Shared no Swift
      isStatic = true
    }
  }
  // Só Kotlin/Wasm na Web (sem o alvo js): mais rápido, e build e testes da Web rodam uma vez só.
  @OptIn(ExperimentalWasmDsl::class)
  wasmJs {
    browser()
    binaries.executable() // exigido pelo Compose 1.13 para empacotar os testes Web com webpack (CMP-4906)
  }

  sourceSets {
    commonMain.dependencies {
      api(project(":core"))
      implementation(libs.compose.runtime)
      implementation(libs.compose.foundation)
      implementation(libs.compose.material3)
      implementation(libs.compose.ui)
      implementation(libs.compose.uiToolingPreview)
      implementation(libs.androidx.lifecycle.viewmodelCompose)
      implementation(libs.androidx.lifecycle.runtimeCompose)
    }
    commonTest.dependencies {
      implementation(libs.kotlin.test)
      implementation(libs.kotlinx.coroutines.test)
    }
    jvmTest.dependencies {
      implementation(libs.compose.uiTest)
      implementation(compose.desktop.currentOs)
      implementation(libs.roborazzi.compose.desktop) // captureRoboImage no Desktop
      implementation(libs.kotlinx.coroutines.swing) // Dispatchers.Main do Desktop (viewModelScope), como no desktopApp
    }
  }
}
