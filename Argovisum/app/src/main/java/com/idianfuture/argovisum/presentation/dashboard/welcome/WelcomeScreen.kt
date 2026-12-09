package com.idianfuture.argovisum.presentation.dashboard.welcome

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.navigation.NavHostController
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumCard
import com.idianfuture.argovisum.ui.theme.*

@Composable
fun WelcomeScreen(navController: NavHostController) {
    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(DarkBG)
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(24.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(24.dp)
        ) {
            Spacer(modifier = Modifier.height(40.dp))

            // Logo
            Text(
                text = "Argovisum",
                fontSize = 28.sp,
                fontWeight = FontWeight.Bold,
                color = CyanNeon,
                letterSpacing = 1.5.sp
            )

            // Welcome Message
            Text(
                text = "Welcome back, Godfrey 👋",
                fontSize = 20.sp,
                fontWeight = FontWeight.Bold,
                color = TextWhite
            )

            Text(
                text = "CS & IT | 3RD YEAR | SRM UNIVERSITY",
                fontSize = 12.sp,
                color = TextGray,
                fontWeight = FontWeight.Medium
            )

            Spacer(modifier = Modifier.height(24.dp))

            // Stats Cards
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                WelcomeStatCard(
                    icon = "🔥",
                    label = "5-Day",
                    value = "Streak",
                    modifier = Modifier.weight(1f)
                )
                WelcomeStatCard(
                    icon = "🏅",
                    label = "18",
                    value = "Badges",
                    modifier = Modifier.weight(1f)
                )
            }

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                WelcomeStatCard(
                    icon = "⚡",
                    label = "Level",
                    value = "12",
                    modifier = Modifier.weight(1f)
                )
            }

            Spacer(modifier = Modifier.height(24.dp))

            // Motivational Quote
            ArgovisumCard(
                borderColor = MagentaNeon,
                backgroundColor = MagentaNeon.copy(alpha = 0.05f)
            ) {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(20.dp),
                    horizontalAlignment = Alignment.CenterHorizontally
                ) {
                    Text(
                        text = "\"",
                        fontSize = 36.sp,
                        color = MagentaNeon,
                        fontWeight = FontWeight.Bold
                    )
                    Text(
                        text = "The expert in anything was once a beginner.",
                        fontSize = 14.sp,
                        color = TextWhite,
                        fontWeight = FontWeight.Medium,
                        modifier = Modifier.padding(vertical = 8.dp)
                    )
                    Text(
                        text = "\"",
                        fontSize = 36.sp,
                        color = MagentaNeon,
                        fontWeight = FontWeight.Bold
                    )
                }
            }

            Spacer(modifier = Modifier.height(32.dp))

            // Loading text (simulating dashboard load)
            Text(
                text = "Loading your dashboard...",
                fontSize = 12.sp,
                color = TextGray,
                fontWeight = FontWeight.Medium
            )

            Spacer(modifier = Modifier.height(40.dp))
        }
    }
}

@Composable
private fun WelcomeStatCard(
    icon: String,
    label: String,
    value: String,
    modifier: Modifier = Modifier
) {
    ArgovisumCard(
        borderColor = CyanNeon,
        modifier = modifier
    ) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .padding(16.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            Text(text = icon, fontSize = 24.sp)
            Text(
                text = label,
                fontSize = 10.sp,
                color = TextGray,
                fontWeight = FontWeight.Medium
            )
            Text(
                text = value,
                fontSize = 12.sp,
                fontWeight = FontWeight.Bold,
                color = TextWhite
            )
        }
    }
}
