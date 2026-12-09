package com.idianfuture.argovisum.presentation.visualizer.code_tracer

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.ArrowForward
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.navigation.NavHostController
import androidx.compose.ui.graphics.Color
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumCard
import com.idianfuture.argovisum.ui.theme.*

import androidx.lifecycle.viewmodel.compose.viewModel
import com.idianfuture.argovisum.presentation.algorithms.AlgorithmViewModel

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun CodeTracerScreen(
    navController: NavHostController,
    algorithmId: String? = "quick_sort",
    viewModel: AlgorithmViewModel = viewModel()
) {
    LaunchedEffect(algorithmId) {
        viewModel.selectAlgorithm(algorithmId ?: "quick_sort")
    }

    val selectedAlgoState = viewModel.selectedAlgorithm.collectAsState()
    val algo = selectedAlgoState.value
    val stepsState = viewModel.simulationSteps.collectAsState()
    val steps = stepsState.value

    var stepIndex by remember { mutableStateOf(0) }

    val codeLines = algo?.codeTemplate?.lines() ?: emptyList()

    val tracerSteps = steps.mapIndexed { index, step ->
        TracerStep(
            activeLine = when (algorithmId) {
                "bubble_sort" -> when (index % 4) {
                    0 -> 2
                    1 -> 3
                    2 -> 4
                    else -> 5
                }
                "binary_search" -> when (index % 3) {
                    0 -> 4
                    1 -> 5
                    else -> 6
                }
                else -> when (index % 4) {
                    0 -> 1
                    1 -> 2
                    2 -> 3
                    else -> 4
                }
            },
            variables = listOf(
                Variable("Array", step.array.toString()),
                Variable("Pivot Index", step.pivotIdx.toString()),
                Variable("Active L", step.activeL.toString()),
                Variable("Active R", step.activeR.toString())
            ),
            callStack = listOf("${algo?.name ?: "Algorithm"}(arr)"),
            lineExplanation = step.stateMsg
        )
    }

    if (codeLines.isEmpty() || tracerSteps.isEmpty()) {
        Box(
            modifier = Modifier
                .fillMaxSize()
                .background(DarkBG),
            contentAlignment = Alignment.Center
        ) {
            CircularProgressIndicator(color = CyanNeon)
        }
        return
    }


    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(DarkBG)
    ) {
        Column(
            modifier = Modifier.fillMaxSize()
        ) {
            // Header
            TopAppBar(
                title = {
                    Text(
                        text = "Trace Code Workspace",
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
                    .fillMaxSize()
                    .padding(24.dp)
                    .verticalScroll(rememberScrollState()),
                verticalArrangement = Arrangement.spacedBy(20.dp)
            ) {
                // Code highlighting panel
                Text(
                    text = "STEP-BY-STEP SOURCE TRACER",
                    fontSize = 12.sp,
                    color = TextDarkGray,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 0.5.sp
                )

                ArgovisumCard(borderColor = CyanNeon) {
                    Column(
                        modifier = Modifier
                            .background(SurfaceDark)
                            .padding(16.dp)
                    ) {
                        codeLines.forEachIndexed { idx, line ->
                            val isHighlighted = idx + 1 == tracerSteps[stepIndex].activeLine
                            Row(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .background(
                                        if (isHighlighted) CyanNeon.copy(alpha = 0.15f) else Color.Transparent,
                                        RoundedCornerShape(4.dp)
                                    )
                                    .padding(vertical = 4.dp, horizontal = 8.dp),
                                horizontalArrangement = Arrangement.spacedBy(12.dp)
                            ) {
                                Text(
                                    text = (idx + 1).toString().padStart(2),
                                    color = if (isHighlighted) CyanNeon else TextDarkGray,
                                    fontSize = 13.sp,
                                    fontFamily = FontFamily.Monospace
                                )
                                Text(
                                    text = line,
                                    color = if (isHighlighted) TextWhite else TextGray,
                                    fontSize = 13.sp,
                                    fontFamily = FontFamily.Monospace,
                                    fontWeight = if (isHighlighted) FontWeight.Bold else FontWeight.Normal
                                )
                            }
                        }
                    }
                }

                // Call Stack & Variables panel
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(16.dp)
                ) {
                    // Variables Box
                    Column(modifier = Modifier.weight(1f)) {
                        Text(
                            text = "VARIABLES",
                            fontSize = 11.sp,
                            color = TextDarkGray,
                            fontWeight = FontWeight.Bold,
                            modifier = Modifier.padding(bottom = 6.dp)
                        )
                        ArgovisumCard(borderColor = PurpleNeon) {
                            Column(
                                modifier = Modifier.padding(12.dp),
                                verticalArrangement = Arrangement.spacedBy(6.dp)
                            ) {
                                tracerSteps[stepIndex].variables.forEach { variable ->
                                    Row(
                                        modifier = Modifier.fillMaxWidth(),
                                        horizontalArrangement = Arrangement.SpaceBetween
                                    ) {
                                        Text(text = variable.name, fontSize = 11.sp, color = TextGray)
                                        Text(text = variable.value, fontSize = 11.sp, color = PurpleNeon, fontWeight = FontWeight.Bold)
                                    }
                                }
                            }
                        }
                    }

                    // Call Stack Box
                    Column(modifier = Modifier.weight(1f)) {
                        Text(
                            text = "CALL STACK",
                            fontSize = 11.sp,
                            color = TextDarkGray,
                            fontWeight = FontWeight.Bold,
                            modifier = Modifier.padding(bottom = 6.dp)
                        )
                        ArgovisumCard(borderColor = MagentaNeon) {
                            Column(
                                modifier = Modifier.padding(12.dp),
                                verticalArrangement = Arrangement.spacedBy(6.dp)
                            ) {
                                tracerSteps[stepIndex].callStack.forEach { func ->
                                    Text(
                                        text = func,
                                        fontSize = 11.sp,
                                        color = TextWhite,
                                        fontFamily = FontFamily.Monospace
                                    )
                                }
                            }
                        }
                    }
                }

                // Step controllers & explanation
                ArgovisumCard(borderColor = GoldenYellow) {
                    Column(
                        modifier = Modifier.padding(16.dp),
                        verticalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
                        Text(
                            text = tracerSteps[stepIndex].lineExplanation,
                            fontSize = 13.sp,
                            color = TextWhite,
                            lineHeight = 18.sp
                        )

                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Button(
                                onClick = { if (stepIndex > 0) stepIndex-- },
                                enabled = stepIndex > 0,
                                colors = ButtonDefaults.buttonColors(containerColor = SurfaceDark)
                            ) {
                                Icon(Icons.Default.ArrowBack, contentDescription = "Prev", tint = TextWhite)
                                Spacer(modifier = Modifier.width(4.dp))
                                Text("Previous", color = TextWhite)
                            }

                            Button(
                                onClick = { if (stepIndex < tracerSteps.size - 1) stepIndex++ },
                                enabled = stepIndex < tracerSteps.size - 1,
                                colors = ButtonDefaults.buttonColors(containerColor = CyanNeon)
                            ) {
                                Text("Next Step", color = DarkBG, fontWeight = FontWeight.Bold)
                                Spacer(modifier = Modifier.width(4.dp))
                                Icon(Icons.Default.ArrowForward, contentDescription = "Next", tint = DarkBG)
                            }
                        }
                    }
                }
            }
        }
    }
}

private data class TracerStep(
    val activeLine: Int,
    val variables: List<Variable>,
    val callStack: List<String>,
    val lineExplanation: String
)

private data class Variable(
    val name: String,
    val value: String
)
