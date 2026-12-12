pluginManagement {
  repositories {
    google {
      mavenContent {
        includeGroupAndSubgroups("androidx")
        includeGroupAndSubgroups("com.android")
        includeGroupAndSubgroups("com.google")
      }
    }
    mavenCentral()
    gradlePluginPortal()
  }
}

plugins {
  // Baixa o JDK do toolchain se ele não estiver instalado.
  id("org.gradle.toolchains.foojay-resolver-convention") version "1.0.0"
}

dependencyResolutionManagement {
  repositories {
    google {
      mavenContent {
        includeGroupAndSubgroups("androidx")
        includeGroupAndSubgroups("com.android")
        includeGroupAndSubgroups("com.google")
      }
    }
    mavenCentral()
  }
}

rootProject.name = "LabKit"

include(":core") //       o lab: Kotlin puro em commonMain, testado em todos os alvos
include(":cli") //        o comando lab (JVM)
include(":shared") //     a interface Compose comum (telas, ViewModel)
include(":androidApp") // cascas finas: só o ponto de entrada de cada plataforma
include(":desktopApp")
include(":webApp")
// iosApp/ é o projeto Xcode (abra no Xcode); ele chama :shared:embedAndSignAppleFrameworkForXcode.
