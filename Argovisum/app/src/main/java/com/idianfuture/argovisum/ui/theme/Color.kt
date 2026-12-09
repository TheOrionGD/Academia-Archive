package com.idianfuture.argovisum.ui.theme

import androidx.compose.ui.graphics.Color

// ========== Argovisum Spatial Design System Colors ==========

// Primary Electric Cyan
val CyanNeon = Color(0xFF00DAF3)       // Electric Cyan

// Secondary Neon Violet
val MagentaNeon = Color(0xFFCDBDFF)    // Neon Violet / Purple
val PurpleNeon = Color(0xFF9070FF)     // Vibrant Purple-violet

// Secondary Neon Colors
val GoldenYellow = Color(0xFFFFD700)   // Golden yellow for badges
val LimeGreen = Color(0xFF22EF7E)      // Luminous success green
val OrangeNeon = Color(0xFFFF6B00)     // Orange for warnings

// Background & Surface Colors (Argovisum Spatial Design System spec)
val DarkBG = Color(0xFF131318)         // surface / background
val DarkerBG = Color(0xFF0E0E13)       // surface-container-lowest
val SurfaceDark = Color(0xFF1F1F25)    // surface-container
val SurfaceDarkHigh = Color(0xFF2A292F)// surface-container-high

// Text Colors
val TextWhite = Color(0xFFE4E1E9)      // on-surface / on-background
val TextGray = Color(0xFFBAC9CC)       // on-surface-variant
val TextDarkGray = Color(0xFF849396)   // outline

// Gradient Colors (for borders & accents)
val CyanBorder = Color(0xFF00DAF3).copy(alpha = 0.3f)
val MagentaBorder = Color(0xFFCDBDFF).copy(alpha = 0.3f)

// Status Colors
val SuccessGreen = Color(0xFF22EF7E)   // tertiary-container / Success Green
val ErrorRed = Color(0xFFFFA8A8)       // error
val WarningOrange = Color(0xFFFFB22C)
val InfoBlue = Color(0xFF00BFFF)

// Legacy (kept for compatibility)
val Purple80 = CyanNeon
val PurpleGrey80 = PurpleNeon
val Pink80 = MagentaNeon

val Purple40 = CyanNeon
val PurpleGrey40 = MagentaNeon
val Pink40 = PurpleNeon

// Light Theme
val LightBG = Color(0xFFF5F7FA)        // Light neutral background
val LightSurface = Color(0xFFFFFFFF)   // White surface
val LightText = Color(0xFF1A1F3A)      // Dark text