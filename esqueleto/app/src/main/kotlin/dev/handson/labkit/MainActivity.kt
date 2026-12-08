package dev.handson.labkit

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.runtime.CompositionLocalProvider
import dev.handson.labkit.core.designsystem.AppTheme
import dev.handson.labkit.core.di.LocalAppContainer
import dev.handson.labkit.core.navigation.AppNavigation

class MainActivity : ComponentActivity() {
  override fun onCreate(savedInstanceState: Bundle?) {
    enableEdgeToEdge()
    super.onCreate(savedInstanceState)
    val container = (application as LabKitApp).container
    setContent {
      CompositionLocalProvider(LocalAppContainer provides container) {
        AppTheme {
          AppNavigation()
        }
      }
    }
  }
}
