package dev.handson.labkit.core.designsystem

import android.os.Build
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.dynamicDarkColorScheme
import androidx.compose.material3.dynamicLightColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext

private val LightColors = lightColorScheme(
  primary = Color(0xFF00506E),
  primaryContainer = Color(0xFFCFEAFD),
  secondary = Color(0xFF486271),
  tertiary = Color(0xFF613A73),
)

private val DarkColors = darkColorScheme(
  primary = Color(0xFF87CFF9),
  primaryContainer = Color(0xFF005C7D),
  secondary = Color(0xFFB0CADC),
  tertiary = Color(0xFFE6B5F8),
)

/** Tema do app. Fica em core/designsystem porque toda feature usa. */
@Composable
fun AppTheme(
  darkTheme: Boolean = isSystemInDarkTheme(),
  dynamicColor: Boolean = true,
  content: @Composable () -> Unit,
) {
  val colorScheme = when {
    dynamicColor && Build.VERSION.SDK_INT >= Build.VERSION_CODES.S -> {
      val context = LocalContext.current
      if (darkTheme) dynamicDarkColorScheme(context) else dynamicLightColorScheme(context)
    }
    darkTheme -> DarkColors
    else -> LightColors
  }
  MaterialTheme(colorScheme = colorScheme, content = content)
}
