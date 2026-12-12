import org.jetbrains.kotlin.gradle.ExperimentalWasmDsl

plugins {
  alias(libs.plugins.kotlin.multiplatform)
  alias(libs.plugins.compose.multiplatform)
  alias(libs.plugins.compose.compiler)
}

kotlin {
  // Kotlin/Wasm: exige navegador com WasmGC (Chrome, Firefox, Safari e Edge atuais).
  @OptIn(ExperimentalWasmDsl::class)
  wasmJs {
    browser()
    binaries.executable()
  }

  sourceSets {
    wasmJsMain.dependencies {
      implementation(project(":shared"))
      implementation(libs.compose.ui)
    }
  }
}
