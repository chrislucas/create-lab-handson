plugins {
  java
  application
}

java { toolchain { languageVersion = JavaLanguageVersion.of(25) } }

tasks.withType<JavaCompile>().configureEach {
  options.encoding = "UTF-8"
  // Aviso é erro: o "lint" do Java no lab é o próprio javac.
  options.compilerArgs.addAll(listOf("-Xlint:all", "-Werror"))
}

dependencies {
  testImplementation(platform(libs.junit.bom))
  testImplementation(libs.junit.jupiter)
  testRuntimeOnly(libs.junit.platform.launcher)
}

application {
  mainClass = "dev.handson.labkit.Main"
  applicationName = "lab" // ./gradlew installDist → build/install/lab/bin/lab
}

tasks.test {
  useJUnitPlatform()
  testLogging {
    events("failed")
    exceptionFormat = org.gradle.api.tasks.testing.logging.TestExceptionFormat.FULL
  }
}
