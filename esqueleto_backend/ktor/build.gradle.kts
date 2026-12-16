plugins {
  alias(libs.plugins.kotlin.jvm)
  alias(libs.plugins.kotlin.serialization)
  application
}

group = "dev.handson.algolab"

kotlin {
  jvmToolchain(17)
  compilerOptions {
    allWarningsAsErrors = true
  }
}

application {
  mainClass = "dev.handson.algolab.server.ApplicationKt"
  // DEBUG=1 liga as rotas /debug/* (relógio manual e os instrumentos do lab). Ver Makefile.
}

dependencies {
  implementation(platform(libs.ktor.bom))
  implementation(libs.ktor.server.core)
  implementation(libs.ktor.server.netty)
  implementation(libs.ktor.server.content.negotiation)
  implementation(libs.ktor.serialization.kotlinx.json)
  implementation(libs.ktor.server.status.pages)
  implementation(libs.ktor.server.call.id)
  implementation(libs.ktor.server.call.logging)
  implementation(libs.kotlinx.serialization.json)
  implementation(libs.kotlinx.coroutines.core)
  runtimeOnly(libs.logback.classic)

  testImplementation(libs.ktor.server.test.host)
  testImplementation(platform(libs.junit.bom))
  testImplementation(libs.junit.jupiter)
  testImplementation(kotlin("test"))
  testRuntimeOnly(libs.junit.platform.launcher)
}

tasks.test {
  useJUnitPlatform()
  systemProperty("contrato.dir", rootDir.resolve("../contrato").absolutePath)
  testLogging {
    events("failed")
    exceptionFormat = org.gradle.api.tasks.testing.logging.TestExceptionFormat.FULL
  }
}

tasks.named<JavaExec>("run") {
  environment("DEBUG", System.getenv("DEBUG") ?: "1")
}
