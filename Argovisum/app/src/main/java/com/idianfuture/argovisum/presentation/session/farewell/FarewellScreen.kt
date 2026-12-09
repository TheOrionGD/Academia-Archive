package com.idianfuture.argovisum.presentation.session.farewell

import androidx.compose.animation.core.*
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.navigation.NavHostController
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumCard
import com.idianfuture.argovisum.ui.theme.*

@Composable
fun FarewellScreen(navController: NavHostController) {
    // Starfield animation state
    val infiniteTransition = rememberInfiniteTransition()
    val starAlpha by infiniteTransition.animateFloat(
        initialValue = 0.2f,
        targetValue = 1.0f,
        animationSpec = infiniteRepeatable(
            animation = tween(1500, easing = LinearEasing),
            repeatMode = RepeatMode.Reverse
        )
    )

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(DarkBG)
    ) {
        // Starfield Canvas
        Canvas(modifier = Modifier.fillMaxSize()) {
            val stars = listOf(
                Offset(100f, 150f), Offset(350f, 80f), Offset(600f, 220f),
                Offset(80f, 500f), Offset(450f, 700f), Offset(700f, 400f),
                Offset(200f, 1000f), Offset(550f, 1150f), Offset(150f, 1300f)
            )
            stars.forEach { pos ->
                drawCircle(
                    color = CyanNeon.copy(alpha = starAlpha),
                    radius = 3f,
                    center = pos
                )
            }
        }

        // Credits Scroll Pane
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(24.dp)
                .verticalScroll(rememberScrollState()),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(24.dp)
        ) {
            Spacer(modifier = Modifier.height(40.dp))

            Text(
                text = "Thank You for Learning",
                fontSize = 24.sp,
                fontWeight = FontWeight.Bold,
                color = CyanNeon
            )
            Text(
                text = "Your spatial neural network is offline.",
                fontSize = 13.sp,
                color = TextGray
            )

            Spacer(modifier = Modifier.height(20.dp))

            // Credit list card
            Text(
                text = "DEVELOPMENT TEAM",
                fontSize = 12.sp,
                color = TextDarkGray,
                fontWeight = FontWeight.Bold,
                letterSpacing = 0.5.sp
            )

            ArgovisumCard(borderColor = PurpleNeon) {
                Column(
                    modifier = Modifier.padding(20.dp),
                    verticalArrangement = Arrangement.spacedBy(16.dp),
                    horizontalAlignment = Alignment.CenterHorizontally
                ) {
                    CreditRow(role = "Project Director", name = "Godfrey")
                    CreditRow(role = "Spatial Designer", name = "Antigravity AI")
                    CreditRow(role = "Lead Architect", name = "Clean Engine Corp")
                }
            }

            Spacer(modifier = Modifier.height(40.dp))

            Text(
                text = "Argovisum v1.0.0",
                fontSize = 11.sp,
                color = TextDarkGray
            )
        }
    }
}

@Composable
private fun CreditRow(role: String, name: String) {
    Column(horizontalAlignment = Alignment.CenterHorizontally) {
        Text(text = role, fontSize = 11.sp, color = TextGray)
        Spacer(modifier = Modifier.height(4.dp))
        Text(text = name, fontSize = 15.sp, fontWeight = FontWeight.Bold, color = TextWhite)
    }
}
