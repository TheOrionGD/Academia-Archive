package com.idianfuture.argovisum.presentation.profile.stats

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.navigation.NavHostController
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumCard
import com.idianfuture.argovisum.ui.theme.*

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun UserStatsScreen(navController: NavHostController) {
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
                        text = "User Statistics",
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
                // Key Stats Grid Row 1
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(16.dp)
                ) {
                    StatBox(label = "Mastered", value = "24", unit = "Algos", modifier = Modifier.weight(1f))
                    StatBox(label = "Accuracy", value = "92", unit = "%", modifier = Modifier.weight(1f))
                }

                // Key Stats Grid Row 2
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(16.dp)
                ) {
                    StatBox(label = "Study Time", value = "42.5", unit = "Hours", modifier = Modifier.weight(1f))
                    StatBox(label = "Max Streak", value = "15", unit = "Days", modifier = Modifier.weight(1f))
                }

                Spacer(modifier = Modifier.height(10.dp))

                // Breakdown section
                Text(
                    text = "ACCURACY BY CATEGORY",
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
                        CategoryProgress(name = "Sorting", percentage = 0.95f, color = CyanNeon)
                        CategoryProgress(name = "Searching", percentage = 0.88f, color = MagentaNeon)
                        CategoryProgress(name = "Graph", percentage = 0.72f, color = PurpleNeon)
                        CategoryProgress(name = "Dynamic Prog.", percentage = 0.60f, color = LimeGreen)
                    }
                }

                Spacer(modifier = Modifier.height(10.dp))

                // Activity summary
                Text(
                    text = "WEEKLY STUDY TIME",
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
                            text = "Daily average: 1.2 hrs/day",
                            fontSize = 13.sp,
                            fontWeight = FontWeight.Medium,
                            color = TextWhite
                        )
                        Row(
                            modifier = Modifier
                                .fillMaxWidth()
                                .height(80.dp),
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.Bottom
                        ) {
                            BarChartItem(day = "Mon", heightPercent = 0.4f)
                            BarChartItem(day = "Tue", heightPercent = 0.8f)
                            BarChartItem(day = "Wed", heightPercent = 0.6f)
                            BarChartItem(day = "Thu", heightPercent = 0.9f)
                            BarChartItem(day = "Fri", heightPercent = 0.3f)
                            BarChartItem(day = "Sat", heightPercent = 0.5f)
                            BarChartItem(day = "Sun", heightPercent = 0.7f)
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun StatBox(label: String, value: String, unit: String, modifier: Modifier = Modifier) {
    ArgovisumCard(modifier = modifier, borderColor = CyanNeon) {
        Column(
            modifier = Modifier.padding(16.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(text = label, fontSize = 11.sp, color = TextGray)
            Spacer(modifier = Modifier.height(8.dp))
            Row(
                verticalAlignment = Alignment.Bottom,
                horizontalArrangement = Arrangement.spacedBy(4.dp)
            ) {
                Text(text = value, fontSize = 28.sp, fontWeight = FontWeight.Bold, color = TextWhite)
                Text(text = unit, fontSize = 12.sp, color = CyanNeon, fontWeight = FontWeight.SemiBold, modifier = Modifier.padding(bottom = 4.dp))
            }
        }
    }
}

@Composable
private fun CategoryProgress(name: String, percentage: Float, color: androidx.compose.ui.graphics.Color) {
    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Text(text = name, fontSize = 12.sp, color = TextWhite, fontWeight = FontWeight.Medium)
            Text(text = "${(percentage * 100).toInt()}%", fontSize = 12.sp, color = color, fontWeight = FontWeight.Bold)
        }
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(6.dp)
                .background(DarkBG, androidx.compose.foundation.shape.RoundedCornerShape(3.dp))
        ) {
            Box(
                modifier = Modifier
                    .fillMaxHeight()
                    .fillMaxWidth(percentage)
                    .background(color, androidx.compose.foundation.shape.RoundedCornerShape(3.dp))
            )
        }
    }
}

@Composable
private fun BarChartItem(day: String, heightPercent: Float) {
    Column(
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(4.dp)
    ) {
        Box(
            modifier = Modifier
                .width(16.dp)
                .fillMaxHeight(heightPercent)
                .background(PurpleNeon, androidx.compose.foundation.shape.RoundedCornerShape(topStart = 4.dp, topEnd = 4.dp))
        )
        Text(text = day, fontSize = 10.sp, color = TextGray)
    }
}
