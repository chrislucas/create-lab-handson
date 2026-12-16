// Servidor do lab (Ktor). Esqueleto do kit: create-lab-handson/esqueleto_backend/ktor (ver README.md).
// Núcleo Kotlin compartilhado com o app? includeBuild("../<nucleo>") aqui e no settings do app.
pluginManagement {
  repositories {
    mavenCentral()
    gradlePluginPortal()
  }
}

dependencyResolutionManagement {
  repositories {
    mavenCentral()
  }
}

plugins {
  id("org.gradle.toolchains.foojay-resolver-convention") version "1.0.0"
}

rootProject.name = "algolab-server"
