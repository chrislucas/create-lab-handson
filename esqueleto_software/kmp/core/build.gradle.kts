import org.jetbrains.kotlin.gradle.ExperimentalWasmDsl

plugins {
  alias(libs.plugins.kotlin.multiplatform)
  alias(libs.plugins.android.kmp.library)
}

kotlin {
  jvmToolchain(21)
  // Aviso é erro: o "lint" do Kotlin no lab é o próprio compilador.
  compilerOptions { allWarningsAsErrors = true }

  // Todos os alvos rodam os MESMOS testes de commonTest: o mesmo resultado em toda plataforma é parte do lab.
  jvm()
  android {
    namespace = "dev.handson.labkit.core"
    compileSdk {
      version = release(libs.versions.android.compileSdk.get().toInt()) {
        minorApiLevel = libs.versions.android.compileSdkMinor.get().toInt()
      }
    }
    minSdk = libs.versions.android.minSdk.get().toInt()
    withHostTest {}
  }
  iosArm64()
  iosSimulatorArm64()
  @OptIn(ExperimentalWasmDsl::class)
  wasmJs {
    nodejs() // testes no Node (o Gradle baixa); não precisa de navegador
  }

  sourceSets {
    commonTest.dependencies {
      implementation(libs.kotlin.test)
    }
  }
}
