package com.idianfuture.argovisum.presentation.visualizer.telemetry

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
fun DiagnosticsScreen(navController: NavHostController) {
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
                        text = "Diagnostics & Telemetry",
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
                val runtime = Runtime.getRuntime()
                val usedMemoryMb = (runtime.totalMemory() - runtime.freeMemory()) / (1024 * 1024)
                val allocatedMemoryMb = runtime.totalMemory() / (1024 * 1024)
                val maxMemoryMb = runtime.maxMemory() / (1024 * 1024)
                val activeThreads = Thread.activeCount()
                val processors = runtime.availableProcessors()

                Text(
                    text = "JVM HEAP TELEMETRY",
                    fontSize = 12.sp,
                    color = TextDarkGray,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 0.5.sp
                )

                // Memory metrics card
                ArgovisumCard(borderColor = CyanNeon) {
                    Column(
                        modifier = Modifier.padding(16.dp),
                        verticalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        DiagnosticMetricRow(label = "Used Heap Memory", value = "$usedMemoryMb MB")
                        DiagnosticMetricRow(label = "Allocated Heap Memory", value = "$allocatedMemoryMb MB")
                        DiagnosticMetricRow(label = "Max Sandbox Heap Limit", value = "$maxMemoryMb MB")
                    }
                }

                Spacer(modifier = Modifier.height(10.dp))

                // Algorithm execution statistics
                Text(
                    text = "DEVICE ENVIRONMENT METRICS",
                    fontSize = 12.sp,
                    color = TextDarkGray,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 0.5.sp
                )

                ArgovisumCard(borderColor = PurpleNeon) {
                    Column(
                        modifier = Modifier.padding(16.dp),
                        verticalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        DiagnosticMetricRow(label = "Active Execution Threads", value = "$activeThreads Threads")
                        DiagnosticMetricRow(label = "Available CPU Processors", value = "$processors Cores")
                    }
                }
            }
        }
    }
}

@Composable
private fun DiagnosticMetricRow(label: String, value: String) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween
    ) {
        Text(text = label, fontSize = 13.sp, color = TextGray)
        Text(text = value, fontSize = 13.sp, fontWeight = FontWeight.Bold, color = TextWhite)
    }
}
