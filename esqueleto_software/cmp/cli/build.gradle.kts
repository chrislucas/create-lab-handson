plugins {
  alias(libs.plugins.kotlin.jvm)
  application
}

kotlin {
  jvmToolchain(21)
  compilerOptions { allWarningsAsErrors = true }
}

dependencies {
  implementation(project(":core"))
}

application {
  mainClass = "dev.handson.labkit.cli.MainKt"
  applicationName = "lab" // ./gradlew :cli:installDist → cli/build/install/lab/bin/lab
}
