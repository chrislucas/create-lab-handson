plugins {
  // Declarados aqui (apply false) para carregar cada plugin uma vez só no classpath.
  alias(libs.plugins.kotlin.multiplatform) apply false
  alias(libs.plugins.kotlin.jvm) apply false
  alias(libs.plugins.android.kmp.library) apply false
  alias(libs.plugins.android.application) apply false
  alias(libs.plugins.compose.multiplatform) apply false
  alias(libs.plugins.compose.compiler) apply false
  alias(libs.plugins.roborazzi) apply false
}
