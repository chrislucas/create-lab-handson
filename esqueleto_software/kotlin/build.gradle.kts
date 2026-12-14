plugins {
  alias(libs.plugins.kotlin.jvm)
  application
}

kotlin {
  jvmToolchain(25)
  // Aviso é erro: o "lint" do Kotlin no lab é o próprio compilador.
  compilerOptions { allWarningsAsErrors = true }
}

dependencies {
  testImplementation(libs.kotlin.test)
  testImplementation(platform(libs.junit.bom))
  testImplementation(libs.junit.jupiter)
  testRuntimeOnly(libs.junit.platform.launcher)
}

application {
  mainClass = "dev.handson.labkit.MainKt"
  applicationName = "lab" // ./gradlew installDist → build/install/lab/bin/lab
}

tasks.test {
  useJUnitPlatform()
  testLogging {
    events("failed")
    exceptionFormat = org.gradle.api.tasks.testing.logging.TestExceptionFormat.FULL
  }
}
