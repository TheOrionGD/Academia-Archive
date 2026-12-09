package com.idianfuture.argovisum.ui.theme

import android.app.Activity
import android.os.Build
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.dynamicDarkColorScheme
import androidx.compose.material3.dynamicLightColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.platform.LocalContext

// Dark Theme Color Scheme (Default for Argovisum)
private val DarkColorScheme = darkColorScheme(
    primary = CyanNeon,
    secondary = MagentaNeon,
    tertiary = PurpleNeon,
    background = DarkBG,
    surface = SurfaceDark,
    onBackground = TextWhite,
    onSurface = TextWhite,
    onPrimary = DarkBG,
    onSecondary = DarkBG,
    onTertiary = DarkBG,
    error = ErrorRed,
    errorContainer = ErrorRed.copy(alpha = 0.1f)
)

// Light Theme Color Scheme
private val LightColorScheme = lightColorScheme(
    primary = CyanNeon,
    secondary = MagentaNeon,
    tertiary = PurpleNeon,
    background = LightBG,
    surface = LightSurface,
    onBackground = LightText,
    onSurface = LightText,
    onPrimary = LightText,
    onSecondary = LightText,
    onTertiary = LightText,
    error = ErrorRed,
    errorContainer = ErrorRed.copy(alpha = 0.1f)
)

@Composable
fun ArgovisumTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    dynamicColor: Boolean = false,
    content: @Composable () -> Unit
) {
    val colorScheme = when {
        dynamicColor && Build.VERSION.SDK_INT >= Build.VERSION_CODES.S -> {
            val context = LocalContext.current
            if (darkTheme) dynamicDarkColorScheme(context) else dynamicLightColorScheme(context)
        }
        darkTheme -> DarkColorScheme
        else -> LightColorScheme
    }

    MaterialTheme(
        colorScheme = colorScheme,
        typography = Typography,
        content = content
    )
}