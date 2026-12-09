package com.idianfuture.argovisum.presentation.auth.splash

import androidx.compose.animation.core.*
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.scale
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.navigation.NavHostController
import com.idianfuture.argovisum.presentation.common.navigation.Route
import com.idianfuture.argovisum.ui.theme.*
import kotlinx.coroutines.delay

@Composable
fun SplashScreen(navController: NavHostController) {
    val scale = remember { Animatable(0.5f) }
    val alpha = remember { Animatable(0f) }

    LaunchedEffect(Unit) {
        // Animate logo entrance
        scale.animateTo(
            targetValue = 1f,
            animationSpec = tween(1000, easing = EaseOutElastic)
        )
        alpha.animateTo(
            targetValue = 1f,
            animationSpec = tween(800)
        )

        // Wait and navigate
        delay(3000)
        navController.navigate(Route.Login.route) {
            popUpTo(Route.Splash.route) { inclusive = true }
        }
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(DarkBG),
        contentAlignment = Alignment.Center
    ) {
        Column(
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center,
            modifier = Modifier.fillMaxSize()
        ) {
            // Neon "A" Logo (Simplified Text Version)
            Box(
                modifier = Modifier
                    .size(120.dp)
                    .scale(scale.value),
                contentAlignment = Alignment.Center
            ) {
                Text(
                    text = "A",
                    fontSize = 100.sp,
                    fontWeight = FontWeight.ExtraBold,
                    color = CyanNeon,
                    letterSpacing = 2.sp
                )
            }

            Spacer(modifier = Modifier.height(40.dp))

            // Argovisum Text
            Text(
                text = "Argovisum",
                fontSize = 32.sp,
                fontWeight = FontWeight.Bold,
                color = CyanNeon,
                letterSpacing = 1.5.sp
            )

            Spacer(modifier = Modifier.height(20.dp))

            // Subtitle
            Text(
                text = "INITIALIZING NEURAL SPATIAL GRID",
                fontSize = 12.sp,
                color = MagentaNeon.copy(alpha = 0.7f),
                letterSpacing = 1.5.sp,
                fontWeight = FontWeight.SemiBold
            )

            Spacer(modifier = Modifier.height(40.dp))

            // Loading indicator
            Box(
                modifier = Modifier
                    .width(200.dp)
                    .height(4.dp)
                    .background(SurfaceDark, shape = androidx.compose.foundation.shape.RoundedCornerShape(2.dp))
            ) {
                Box(
                    modifier = Modifier
                        .fillMaxHeight()
                        .fillMaxWidth(0.7f)
                        .background(CyanNeon, shape = androidx.compose.foundation.shape.RoundedCornerShape(2.dp))
                )
            }

            Spacer(modifier = Modifier.height(20.dp))

            Text(
                text = "PROCESSING...",
                fontSize = 12.sp,
                color = TextGray,
                fontWeight = FontWeight.Medium
            )
        }
    }
}
