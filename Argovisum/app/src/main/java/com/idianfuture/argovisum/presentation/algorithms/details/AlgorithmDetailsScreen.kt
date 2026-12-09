package com.idianfuture.argovisum.presentation.algorithms.details

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation.NavHostController
import com.idianfuture.argovisum.presentation.algorithms.AlgorithmViewModel
import com.idianfuture.argovisum.presentation.common.navigation.Route
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumButton
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumCard
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumSecondaryButton
import com.idianfuture.argovisum.ui.theme.*

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AlgorithmDetailsScreen(
    navController: NavHostController,
    algorithmId: String? = "quick_sort",
    viewModel: AlgorithmViewModel = viewModel()
) {
    LaunchedEffect(algorithmId) {
        viewModel.selectAlgorithm(algorithmId ?: "quick_sort")
    }

    val selectedAlgoState = viewModel.selectedAlgorithm.collectAsState()
    val algo = selectedAlgoState.value

    val name = algo?.name ?: "Loading..."
    val complexity = algo?.timeComplexityAverage ?: "..."
    val spaceComplexity = algo?.spaceComplexity ?: "..."
    val description = algo?.description ?: "..."
    val category = algo?.category ?: "..."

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
                        text = "Algorithm Overview",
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
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = SurfaceDark
                )
            )

            // Content
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(24.dp),
                verticalArrangement = Arrangement.spacedBy(20.dp)
            ) {
                // Name & complexity Card
                ArgovisumCard(borderColor = CyanNeon) {
                    Column(
                        modifier = Modifier.padding(16.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        Text(
                            text = name,
                            fontSize = 22.sp,
                            fontWeight = FontWeight.Bold,
                            color = TextWhite
                        )
                        Divider(color = TextDarkGray.copy(alpha = 0.5f))
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween
                        ) {
                            ComplexityStat(label = "Time Complexity", value = complexity)
                            ComplexityStat(label = "Space Complexity", value = spaceComplexity)
                        }
                    }
                }

                // Description
                Text(
                    text = "ALGORITHM CONCEPT",
                    fontSize = 12.sp,
                    color = TextDarkGray,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 0.5.sp
                )

                Text(
                    text = description,
                    fontSize = 14.sp,
                    color = TextGray,
                    lineHeight = 20.sp
                )

                // Use cases
                Text(
                    text = "COMMON USE CASES",
                    fontSize = 12.sp,
                    color = TextDarkGray,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 0.5.sp
                )

                ArgovisumCard(borderColor = PurpleNeon) {
                    Column(
                        modifier = Modifier.padding(16.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        if (category == "Sorting") {
                            BulletPoint("Organizing large datasets in order for efficient analysis.")
                            BulletPoint("Pre-processing input datasets to allow binary search searches.")
                            BulletPoint("Optimizing database query performance through indexed sorting keys.")
                        } else if (category == "Searching") {
                            BulletPoint("Retrieving item locations from sorted arrays with low overhead.")
                            BulletPoint("Searching dynamic datasets with minimal comparison counts.")
                            BulletPoint("Foundation for query indexes and dictionary search tools.")
                        } else {
                            BulletPoint("Optimizing pathway routing in complex spatial network maps.")
                            BulletPoint("Calculating state transitions and subproblem solutions step-by-step.")
                            BulletPoint("Solving dynamic constraint equations efficiently.")
                        }
                    }
                }

                Spacer(modifier = Modifier.height(20.dp))

                // Actions
                ArgovisumButton(
                    text = "Launch AR Visualizer",
                    onClick = { navController.navigate("ar_visualizer/$algorithmId") }
                )

                ArgovisumSecondaryButton(
                    text = "Compare Algorithms",
                    onClick = { navController.navigate(Route.AlgorithmComparison.route) }
                )
            }
        }
    }
}

@Composable
private fun ComplexityStat(label: String, value: String) {
    Column {
        Text(text = label, fontSize = 11.sp, color = TextGray)
        Text(text = value, fontSize = 15.sp, fontWeight = FontWeight.Bold, color = CyanNeon)
    }
}

@Composable
private fun BulletPoint(text: String) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.spacedBy(8.dp),
        verticalAlignment = Alignment.Top
    ) {
        Text(text = "•", color = PurpleNeon, fontSize = 16.sp)
        Text(text = text, color = TextWhite, fontSize = 13.sp, lineHeight = 18.sp)
    }
}
