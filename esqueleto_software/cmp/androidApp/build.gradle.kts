plugins {
  // AGP 9 já traz o suporte a Kotlin: não aplicar org.jetbrains.kotlin.android.
  alias(libs.plugins.android.application)
  alias(libs.plugins.compose.compiler)
}

kotlin { jvmToolchain(21) }

android {
  namespace = "dev.handson.labkit"
  compileSdk {
    version = release(libs.versions.android.compileSdk.get().toInt()) {
      minorApiLevel = libs.versions.android.compileSdkMinor.get().toInt()
    }
  }
  defaultConfig {
    applicationId = "dev.handson.labkit"
    minSdk = libs.versions.android.minSdk.get().toInt()
    targetSdk = libs.versions.android.targetSdk.get().toInt()
    versionCode = 1
    versionName = "1.0"
  }
  buildFeatures { compose = true }
}

dependencies {
  implementation(project(":shared"))
  implementation(libs.androidx.activity.compose)
  debugImplementation(libs.compose.uiTooling)
}
