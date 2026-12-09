package com.idianfuture.argovisum.presentation.visualizer.formula_overlay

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
fun FormulaOverlayScreen(navController: NavHostController) {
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
                        text = "Formula Reference",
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
                    text = "QUICK SORT MATRICES",
                    fontSize = 12.sp,
                    color = TextDarkGray,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 0.5.sp
                )

                // Complexity summary card
                ArgovisumCard(borderColor = CyanNeon) {
                    Column(
                        modifier = Modifier.padding(16.dp),
                        verticalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        FormulaTextRow(label = "Worst Case", equation = "T(n) = T(n-1) + O(n) = O(n²)")
                        FormulaTextRow(label = "Average Case", equation = "T(n) = 2T(n/2) + O(n) = O(n log n)")
                        FormulaTextRow(label = "Best Case", equation = "T(n) = 2T(n/2) + O(n) = O(n log n)")
                        FormulaTextRow(label = "Space Complexity", equation = "S(n) = O(log n) [Auxiliary]")
                    }
                }

                Spacer(modifier = Modifier.height(10.dp))

                // Detailed Mathematical Proof Section
                Text(
                    text = "RECURRENCE RELATIONS",
                    fontSize = 12.sp,
                    color = TextDarkGray,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 0.5.sp
                )

                ArgovisumCard(borderColor = PurpleNeon) {
                    Column(
                        modifier = Modifier.padding(16.dp),
                        verticalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
                        Text(
                            text = "Best Case Analysis",
                            fontSize = 14.sp,
                            fontWeight = FontWeight.Bold,
                            color = PurpleNeon
                        )
                        Text(
                            text = "Occurs when the partition process always divides the array into two equal halves. Each step takes linear partition time O(n).",
                            fontSize = 13.sp,
                            color = TextGray,
                            lineHeight = 18.sp
                        )
                        Divider(color = TextDarkGray.copy(alpha = 0.3f))
                        Text(
                            text = "Worst Case Analysis",
                            fontSize = 14.sp,
                            fontWeight = FontWeight.Bold,
                            color = PurpleNeon
                        )
                        Text(
                            text = "Occurs when the pivot is consistently the smallest or largest element. This yields subproblems of size 0 and n-1, leading to quadratic time complexity.",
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

@Composable
private fun FormulaTextRow(label: String, equation: String) {
    Column {
        Text(text = label, fontSize = 11.sp, color = TextGray)
        Text(text = equation, fontSize = 14.sp, fontWeight = FontWeight.Bold, color = CyanNeon)
    }
}
