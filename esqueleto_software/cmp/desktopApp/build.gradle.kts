import org.jetbrains.compose.desktop.application.dsl.TargetFormat

plugins {
  alias(libs.plugins.kotlin.jvm)
  alias(libs.plugins.compose.multiplatform)
  alias(libs.plugins.compose.compiler)
}

kotlin { jvmToolchain(21) }

dependencies {
  implementation(project(":shared"))
  implementation(compose.desktop.currentOs)
  implementation(libs.kotlinx.coroutines.swing) // Dispatchers.Main no Desktop
}

compose.desktop {
  application {
    mainClass = "dev.handson.labkit.desktop.MainKt"
    // O skiko carrega a biblioteca nativa com System.load; evita o aviso de "restricted method" do JDK 22+.
    jvmArgs += "--enable-native-access=ALL-UNNAMED"
    nativeDistributions {
      targetFormats(TargetFormat.Dmg, TargetFormat.Msi, TargetFormat.Deb)
      packageName = "LabKit"
      packageVersion = "1.0.0"
    }
  }
}
