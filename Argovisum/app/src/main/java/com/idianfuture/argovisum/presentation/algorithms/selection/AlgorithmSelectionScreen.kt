package com.idianfuture.argovisum.presentation.algorithms.selection

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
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
fun AlgorithmSelectionScreen(navController: NavHostController) {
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
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(SurfaceDark)
                    .padding(24.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                Text(
                    text = "CS & IT Algorithms",
                    fontSize = 20.sp,
                    fontWeight = FontWeight.Bold,
                    color = TextWhite
                )
                Text(
                    text = "Select algorithms to master",
                    fontSize = 12.sp,
                    color = TextGray
                )
            }

            // Content
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(24.dp),
                verticalArrangement = Arrangement.spacedBy(16.dp)
            ) {
                // Algorithm Categories
                AlgorithmCategory(
                    title = "Sorting Algorithms",
                    algorithms = listOf(
                        AlgorithmItem("quick_sort", "Quick Sort", "O(n log n)", CyanNeon),
                        AlgorithmItem("merge_sort", "Merge Sort", "O(n log n)", MagentaNeon),
                        AlgorithmItem("bubble_sort", "Bubble Sort", "O(n²)", PurpleNeon),
                        AlgorithmItem("selection_sort", "Selection Sort", "O(n²)", LimeGreen)
                    ),
                    navController = navController
                )

                AlgorithmCategory(
                    title = "Searching Algorithms",
                    algorithms = listOf(
                        AlgorithmItem("binary_search", "Binary Search", "O(log n)", CyanNeon),
                        AlgorithmItem("linear_search", "Linear Search", "O(n)", MagentaNeon)
                    ),
                    navController = navController
                )

                AlgorithmCategory(
                    title = "Graph Algorithms",
                    algorithms = listOf(
                        AlgorithmItem("dijkstra", "Dijkstra's Algorithm", "O(V²)", CyanNeon),
                        AlgorithmItem("bfs", "BFS", "O(V + E)", MagentaNeon),
                        AlgorithmItem("dfs", "DFS", "O(V + E)", PurpleNeon)
                    ),
                    navController = navController
                )

                AlgorithmCategory(
                    title = "Dynamic Programming",
                    algorithms = listOf(
                        AlgorithmItem("knapsack", "Knapsack Problem", "O(nW)", CyanNeon),
                        AlgorithmItem("fibonacci", "Fibonacci", "O(n)", MagentaNeon)
                    ),
                    navController = navController
                )

                Spacer(modifier = Modifier.height(40.dp))
            }
        }
    }
}

@Composable
private fun AlgorithmCategory(
    title: String,
    algorithms: List<AlgorithmItem>,
    navController: NavHostController
) {
    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Text(
            text = title,
            fontSize = 14.sp,
            fontWeight = FontWeight.Bold,
            color = CyanNeon,
            letterSpacing = 0.5.sp
        )

        algorithms.forEach { algorithm ->
            AlgorithmCard(algorithm = algorithm, navController = navController)
        }
    }
}

@Composable
private fun AlgorithmCard(
    algorithm: AlgorithmItem,
    navController: NavHostController
) {
    ArgovisumCard(
        borderColor = algorithm.color,
        modifier = Modifier
            .fillMaxWidth()
            .clickable { navController.navigate("algorithm_details/${algorithm.id}") }
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(16.dp),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                Text(
                    text = algorithm.name,
                    fontSize = 14.sp,
                    fontWeight = FontWeight.SemiBold,
                    color = TextWhite
                )
                Text(
                    text = "Time Complexity: ${algorithm.complexity}",
                    fontSize = 12.sp,
                    color = TextGray
                )
            }

            Text(
                text = "→",
                fontSize = 20.sp,
                color = algorithm.color
            )
        }
    }
}

private data class AlgorithmItem(
    val id: String,
    val name: String,
    val complexity: String,
    val color: androidx.compose.ui.graphics.Color
)
