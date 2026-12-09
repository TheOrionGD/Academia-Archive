package com.idianfuture.argovisum.presentation.quiz.results

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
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
import com.idianfuture.argovisum.ui.theme.*

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun QuizResultsScreen(
    navController: NavHostController,
    algorithmId: String? = "quick_sort"
) {
    val name = when (algorithmId) {
        "bubble_sort" -> "Bubble Sort"
        "binary_search" -> "Binary Search"
        else -> "Quick Sort"
    }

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
                        text = "Quiz Results",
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
                // Score card
                ArgovisumCard(borderColor = GoldenYellow) {
                    Column(
                        modifier = Modifier.padding(24.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
                        Text(text = "🏆", fontSize = 56.sp)
                        Text(
                            text = "PERFECT SCORE!",
                            fontSize = 18.sp,
                            fontWeight = FontWeight.Bold,
                            color = GoldenYellow,
                            letterSpacing = 0.5.sp
                        )
                        Row(
                            verticalAlignment = Alignment.Bottom,
                            horizontalArrangement = Arrangement.spacedBy(4.dp)
                        ) {
                            Text(text = "100", fontSize = 48.sp, fontWeight = FontWeight.Bold, color = TextWhite)
                            Text(text = "% Correct", fontSize = 16.sp, color = TextGray, modifier = Modifier.padding(bottom = 8.dp))
                        }
                    }
                }

                // Stats breakdown
                ArgovisumCard(borderColor = CyanNeon) {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(16.dp),
                        horizontalArrangement = Arrangement.SpaceAround
                    ) {
                        ResultSummaryMetric(label = "XP Earned", value = "+300 XP", color = CyanNeon)
                        ResultSummaryMetric(label = "Time Taken", value = "48 Secs", color = PurpleNeon)
                        ResultSummaryMetric(label = "Accuracy", value = "100%", color = SuccessGreen)
                    }
                }

                // Badge unlocked showcase
                ArgovisumCard(borderColor = MagentaNeon) {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(16.dp),
                        horizontalArrangement = Arrangement.spacedBy(16.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text(text = "🏅", fontSize = 36.sp)
                        Column {
                            Text(
                                text = "$name — Gold Badge Earned!",
                                fontSize = 13.sp,
                                fontWeight = FontWeight.Bold,
                                color = TextWhite
                            )
                            Text(
                                text = "Earned on June 19, 2026. Added to your Trophy Room.",
                                fontSize = 11.sp,
                                color = TextGray
                            )
                        }
                    }
                }

                Spacer(modifier = Modifier.height(20.dp))

                // Actions
                ArgovisumButton(
                    text = "Return to Dashboard",
                    onClick = { navController.navigate(Route.Home.route) }
                )

                ArgovisumSecondaryButton(
                    text = "Retry Quiz",
                    onClick = { navController.navigate("quiz_arena/$algorithmId") }
                )
            }
        }
    }
}

@Composable
private fun ResultSummaryMetric(label: String, value: String, color: androidx.compose.ui.graphics.Color) {
    Column(horizontalAlignment = Alignment.CenterHorizontally) {
        Text(text = label, fontSize = 11.sp, color = TextGray)
        Spacer(modifier = Modifier.height(4.dp))
        Text(text = value, fontSize = 14.sp, fontWeight = FontWeight.Bold, color = color)
    }
}
