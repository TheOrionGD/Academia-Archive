package com.idianfuture.argovisum.presentation.session.summary

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.navigation.NavHostController
import com.idianfuture.argovisum.presentation.common.navigation.Route
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumButton
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumCard
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumSecondaryButton
import com.idianfuture.argovisum.presentation.common.ui.ExitConfirmationDialog
import com.idianfuture.argovisum.ui.theme.*

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun SessionSummaryScreen(navController: NavHostController) {
    var showExitDialog by remember { mutableStateOf(false) }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(DarkBG)
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
        ) {
            // Header
            TopAppBar(
                title = {
                    Text(
                        text = "Session Completed",
                        fontSize = 18.sp,
                        fontWeight = FontWeight.Bold,
                        color = TextWhite
                    )
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = SurfaceDark)
            )

            // Content
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(24.dp),
                verticalArrangement = Arrangement.spacedBy(20.dp),
                horizontalAlignment = Alignment.CenterHorizontally
            ) {
                // Celebration Title
                Text(
                    text = "Fantastic Effort! 🔥",
                    fontSize = 24.sp,
                    fontWeight = FontWeight.Bold,
                    color = CyanNeon
                )
                Text(
                    text = "You've successfully secured your milestones today. Here's what you achieved:",
                    fontSize = 13.sp,
                    color = TextGray,
                    textAlign = androidx.compose.ui.text.style.TextAlign.Center,
                    lineHeight = 18.sp
                )

                // Stats breakdown cards
                ArgovisumCard(borderColor = PurpleNeon) {
                    Column(
                        modifier = Modifier.padding(16.dp),
                        verticalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
                        SummaryStatItem("Algorithms Explored", "3 Categories", "Quick Sort, Binary, Bubble")
                        Divider(color = TextDarkGray.copy(alpha = 0.3f))
                        SummaryStatItem("Active Study Duration", "42 Mins", "Target study slot: 45m")
                        Divider(color = TextDarkGray.copy(alpha = 0.3f))
                        SummaryStatItem("Rewards Earned", "+320 XP", "Includes 1 Gold Badge ⭐")
                    }
                }

                Spacer(modifier = Modifier.height(20.dp))

                // Action controls
                ArgovisumButton(
                    text = "Continue Study Session",
                    onClick = { navController.navigate(Route.Home.route) }
                )

                ArgovisumSecondaryButton(
                    text = "Complete & Close App",
                    onClick = { showExitDialog = true }
                )
            }
        }

        // Streak Warning exit dialog
        if (showExitDialog) {
            ExitConfirmationDialog(
                onConfirm = {
                    showExitDialog = false
                    navController.navigate(Route.Farewell.route)
                },
                onDismiss = { showExitDialog = false }
            )
        }
    }
}

@Composable
private fun SummaryStatItem(label: String, value: String, description: String) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically
    ) {
        Column {
            Text(text = label, fontSize = 13.sp, fontWeight = FontWeight.Bold, color = TextWhite)
            Text(text = description, fontSize = 11.sp, color = TextGray)
        }
        Text(text = value, fontSize = 14.sp, fontWeight = FontWeight.Bold, color = CyanNeon)
    }
}
