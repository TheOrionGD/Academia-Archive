package com.idianfuture.argovisum.presentation.quiz.feedback

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.navigation.NavHostController
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumCard
import com.idianfuture.argovisum.ui.theme.*

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun QuizFeedbackScreen(navController: NavHostController) {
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
                        text = "Question Review",
                        fontSize = 18.sp,
                        fontWeight = FontWeight.Bold,
                        color = TextWhite
                    )
                },
                navigationIcon = {
                    IconButton(onClick = { navController.popBackStack() }) {
                        Icon(
                            imageVector = Icons.Default.ArrowBack,
                            contentDescription = "Back",
                            tint = CyanNeon
                        )
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = SurfaceDark)
            )

            // Content
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(24.dp),
                verticalArrangement = Arrangement.spacedBy(20.dp)
            ) {
                Text(
                    text = "DETAILED FEEDBACK",
                    fontSize = 12.sp,
                    color = TextDarkGray,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 0.5.sp
                )

                ArgovisumCard(borderColor = ErrorRed) {
                    Column(
                        modifier = Modifier.padding(16.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Text(
                            text = "Incorrect Answer Selected",
                            fontSize = 14.sp,
                            fontWeight = FontWeight.Bold,
                            color = ErrorRed
                        )
                        Text(
                            text = "Your Answer: O(n)\nCorrect Answer: O(n log n)",
                            fontSize = 13.sp,
                            color = TextWhite,
                            lineHeight = 18.sp
                        )
                    }
                }

                ArgovisumCard(borderColor = SuccessGreen) {
                    Column(
                        modifier = Modifier.padding(16.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Text(
                            text = "Why is it O(n log n)?",
                            fontSize = 14.sp,
                            fontWeight = FontWeight.Bold,
                            color = SuccessGreen
                        )
                        Text(
                            text = "Quick Sort divides the array into sub-arrays around a pivot. On average, the partition splits the array roughly in half. The height of the recursion tree is log n, and at each level, the total partition work is O(n), giving a total running time of O(n log n).",
                            fontSize = 13.sp,
                            color = TextGray,
                            lineHeight = 18.sp
                        )
                    }
                }
            }
        }
    }
}
