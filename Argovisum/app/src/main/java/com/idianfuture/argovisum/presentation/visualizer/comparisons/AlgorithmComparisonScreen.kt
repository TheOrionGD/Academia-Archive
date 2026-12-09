package com.idianfuture.argovisum.presentation.visualizer.comparisons

import androidx.compose.animation.core.*
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.navigation.NavHostController
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumButton
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumCard
import com.idianfuture.argovisum.ui.theme.*
import kotlinx.coroutines.delay

import io.github.sceneview.Scene
import io.github.sceneview.rememberEngine
import io.github.sceneview.rememberModelLoader
import io.github.sceneview.rememberMaterialLoader
import io.github.sceneview.node.CubeNode
import dev.romainguy.kotlin.math.Float3

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AlgorithmComparisonScreen(navController: NavHostController) {
    var isSimulating by remember { mutableStateOf(false) }
    var step by remember { mutableStateOf(0) }

    // Mock arrays representing quick sort and bubble sort steps
    val quickSortSteps = listOf(
        listOf(18, 5, 12, 9, 14, 7), // Unsorted
        listOf(7, 5, 12, 9, 14, 18), // Pivot 18 partitioned
        listOf(7, 5, 9, 12, 14, 18), // Pivot 12 partitioned
        listOf(5, 7, 9, 12, 14, 18), // Fully sorted
        listOf(5, 7, 9, 12, 14, 18)
    )

    val bubbleSortSteps = listOf(
        listOf(18, 5, 12, 9, 14, 7), // Unsorted
        listOf(5, 12, 9, 14, 7, 18), // 18 bubbled
        listOf(5, 9, 12, 7, 14, 18), // 14 bubbled
        listOf(5, 9, 7, 12, 14, 18), // 12 bubbled
        listOf(5, 7, 9, 12, 14, 18)  // Fully sorted
    )

    val metrics = listOf(
        ComparisonMetric("Swaps", "3", "12"),
        ComparisonMetric("Comparisons", "7", "15"),
        ComparisonMetric("Time Complexity", "O(n log n)", "O(n²)")
    )

    LaunchedEffect(isSimulating) {
        if (isSimulating) {
            while (step < quickSortSteps.size - 1) {
                delay(1200)
                step++
            }
            isSimulating = false
        }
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
                        text = "Algorithm Workspace",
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

            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(24.dp)
                    .verticalScroll(rememberScrollState()),
                verticalArrangement = Arrangement.spacedBy(20.dp)
            ) {
                // Split Screen Comparison Visualizer Panels
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(200.dp),
                    horizontalArrangement = Arrangement.spacedBy(16.dp)
                ) {
                    // Quick Sort Panel
                    Box(modifier = Modifier.weight(1f)) {
                        SortVisualizerPanel(
                            title = "Quick Sort",
                            array = quickSortSteps[step],
                            accentColor = CyanNeon
                        )
                    }

                    // Bubble Sort Panel
                    Box(modifier = Modifier.weight(1f)) {
                        SortVisualizerPanel(
                            title = "Bubble Sort",
                            array = bubbleSortSteps[step],
                            accentColor = MagentaNeon
                        )
                    }
                }

                // Control panel
                ArgovisumCard(borderColor = PurpleNeon) {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(16.dp),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Column {
                            Text(
                                text = if (step >= quickSortSteps.size - 1) "Simulation Completed" else if (isSimulating) "Running Partition..." else "Simulation Paused",
                                fontSize = 14.sp,
                                fontWeight = FontWeight.Bold,
                                color = TextWhite
                            )
                            Text(
                                text = "Step: ${step + 1} / ${quickSortSteps.size}",
                                fontSize = 11.sp,
                                color = TextGray
                            )
                        }

                        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            IconButton(
                                onClick = {
                                    step = 0
                                    isSimulating = false
                                },
                                modifier = Modifier
                                    .background(SurfaceDark, RoundedCornerShape(8.dp))
                                    .border(1.dp, PurpleNeon, RoundedCornerShape(8.dp))
                            ) {
                                Icon(Icons.Default.Refresh, contentDescription = "Reset", tint = PurpleNeon)
                            }

                            IconButton(
                                onClick = { isSimulating = !isSimulating },
                                enabled = step < quickSortSteps.size - 1,
                                modifier = Modifier
                                    .background(if (step < quickSortSteps.size - 1) CyanNeon else SurfaceDark, RoundedCornerShape(8.dp))
                            ) {
                                Icon(
                                    Icons.Default.PlayArrow,
                                    contentDescription = "Play",
                                    tint = if (step < quickSortSteps.size - 1) DarkBG else TextGray
                                )
                            }
                        }
                    }
                }

                // Metrics Table
                Text(
                    text = "LIVE PERFORMANCE METRICS",
                    fontSize = 12.sp,
                    color = TextDarkGray,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 0.5.sp
                )

                ArgovisumCard(borderColor = CyanNeon) {
                    Column(
                        modifier = Modifier.padding(16.dp),
                        verticalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
                        // Header Row
                        Row(modifier = Modifier.fillMaxWidth()) {
                            Text(text = "Metric", modifier = Modifier.weight(1f), fontSize = 12.sp, color = TextGray, fontWeight = FontWeight.Bold)
                            Text(text = "Quick Sort", modifier = Modifier.weight(1f), fontSize = 12.sp, color = CyanNeon, fontWeight = FontWeight.Bold)
                            Text(text = "Bubble Sort", modifier = Modifier.weight(1f), fontSize = 12.sp, color = MagentaNeon, fontWeight = FontWeight.Bold)
                        }
                        Divider(color = TextDarkGray.copy(alpha = 0.3f))

                        metrics.forEach { metric ->
                            Row(modifier = Modifier.fillMaxWidth()) {
                                Text(text = metric.name, modifier = Modifier.weight(1f), fontSize = 13.sp, color = TextWhite)
                                Text(text = metric.valA, modifier = Modifier.weight(1f), fontSize = 13.sp, color = TextWhite)
                                Text(text = metric.valB, modifier = Modifier.weight(1f), fontSize = 13.sp, color = TextWhite)
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun SortVisualizerPanel(
    title: String,
    array: List<Int>,
    accentColor: Color
) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(SurfaceDark, RoundedCornerShape(16.dp))
            .border(1.dp, accentColor.copy(alpha = 0.4f), RoundedCornerShape(16.dp))
            .padding(12.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Text(
            text = title,
            fontSize = 13.sp,
            fontWeight = FontWeight.Bold,
            color = accentColor
        )

        Box(
            modifier = Modifier
                .fillMaxWidth()
                .weight(1f)
        ) {
            val engine = rememberEngine()
            val modelLoader = rememberModelLoader(engine)
            val materialLoader = rememberMaterialLoader(engine)

            val material = remember(materialLoader, accentColor) {
                materialLoader.createColorInstance(
                    color = accentColor,
                    metallic = 0.5f,
                    roughness = 0.2f,
                    reflectance = 0.5f
                )
            }

            val count = array.size
            val spacing = 0.15f
            val startX = -(count - 1) * spacing / 2.0f

            val nodes = remember(array, material) {
                array.mapIndexed { idx, valItem ->
                    val height = (valItem.toFloat() / 20f) * 0.4f + 0.05f
                    val x = startX + idx * spacing
                    val y = height / 2f - 0.2f
                    val z = -1.2f

                    CubeNode(
                        engine = engine,
                        size = Float3(0.08f, height, 0.08f),
                        center = Float3(x, y, z),
                        materialInstance = material
                    )
                }
            }

            Scene(
                modifier = Modifier.fillMaxSize(),
                engine = engine,
                modelLoader = modelLoader,
                childNodes = nodes
            )
        }
    }
}

private data class ComparisonMetric(
    val name: String,
    val valA: String,
    val valB: String
)
