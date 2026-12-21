plugins {
  alias(libs.plugins.android.application)
  // AGP 9 já traz o Kotlin embutido: NÃO aplique org.jetbrains.kotlin.android.
  alias(libs.plugins.compose.compiler)
  alias(libs.plugins.kotlin.serialization) // chaves de navegação (Navigation 3) e JSON dos fakes
}

android {
  namespace = "dev.handson.labkit"
  // Compose BOM 2026.12 exige compileSdk 37.1 (37 "puro" falha no checkAarMetadata).
  compileSdk { version = release(37) { minorApiLevel = 1 } }

  defaultConfig {
    applicationId = "dev.handson.labkit"
    minSdk = 26
    targetSdk = 37
    versionCode = 1
    versionName = "1.0"
  }

  compileOptions {
    sourceCompatibility = JavaVersion.VERSION_17
    targetCompatibility = JavaVersion.VERSION_17
  }

  buildFeatures { compose = true }

  testOptions {
    unitTests {
      // android.util.Log devolve valores padrão em testes JVM em vez de lançar "Method not mocked".
      isReturnDefaultValues = true
      // Necessário só se o tema usar Robolectric (recursos e manifest mesclado).
      // isIncludeAndroidResources = true
    }
  }
}

kotlin { jvmToolchain(17) }

dependencies {
  // Compose
  implementation(platform(libs.androidx.compose.bom))
  implementation(libs.androidx.compose.ui)
  implementation(libs.androidx.compose.ui.tooling.preview)
  implementation(libs.androidx.compose.material3)
  debugImplementation(libs.androidx.compose.ui.tooling)

  // Android / Lifecycle
  implementation(libs.androidx.core.ktx)
  implementation(libs.androidx.activity.compose)
  implementation(libs.androidx.lifecycle.runtime.compose)    // collectAsStateWithLifecycle, LocalLifecycleOwner
  implementation(libs.androidx.lifecycle.viewmodel.compose)

  // Navigation 3
  implementation(libs.androidx.navigation3.runtime)
  implementation(libs.androidx.navigation3.ui)
  implementation(libs.androidx.lifecycle.viewmodel.navigation3) // ViewModel escopado por NavEntry

  // Coroutines / serialização
  implementation(libs.kotlinx.coroutines.android)
  implementation(libs.kotlinx.serialization.json)

  // ── Dependências do TEMA (descomente o que o lab usar; as versões estão no catálogo) ──
  // Koin:        implementation(platform(libs.koin.bom)); implementation(libs.koin.android); implementation(libs.koin.androidx.compose)
  // Rede:        implementation(libs.okhttp); implementation(libs.retrofit); testImplementation(libs.okhttp.mockwebserver)
  // WorkManager: implementation(libs.androidx.work.runtime.ktx); testImplementation(libs.androidx.work.testing)
  // Robolectric: testImplementation(libs.robolectric); testImplementation(libs.androidx.test.core.ktx)
  // Prints das telas (todo lab com tela, PROMPT §5): plugins { alias(libs.plugins.roborazzi) } e
  //              testImplementation(libs.robolectric); testImplementation(libs.roborazzi); testImplementation(libs.roborazzi.compose);
  //              testImplementation(platform(libs.androidx.compose.bom)); testImplementation(libs.androidx.compose.ui.test.junit4);
  //              debugImplementation(libs.androidx.compose.ui.test.manifest); isIncludeAndroidResources = true e
  //              app/src/test/resources/robolectric.properties com sdk=35 (GOTCHAS, Robolectric). Testes com @GraphicsMode(NATIVE).

  // Testes JVM
  testImplementation(libs.junit)
  testImplementation(libs.kotlinx.coroutines.test)
  testImplementation(libs.turbine)
}
