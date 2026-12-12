plugins {
  // Declarados aqui (apply false) para carregar cada plugin uma vez só no classpath.
  alias(libs.plugins.kotlin.multiplatform) apply false
  alias(libs.plugins.kotlin.jvm) apply false
  alias(libs.plugins.android.kmp.library) apply false
}
