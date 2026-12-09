package com.idianfuture.argovisum.presentation.profile.domains

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.navigation.NavHostController
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumCard
import com.idianfuture.argovisum.presentation.common.ui.NeonBadge
import com.idianfuture.argovisum.ui.theme.*

import androidx.lifecycle.viewmodel.compose.viewModel
import com.idianfuture.argovisum.presentation.profile.ProfileViewModel
import androidx.compose.runtime.collectAsState

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ProfileDomainsScreen(
    navController: NavHostController,
    viewModel: ProfileViewModel = viewModel()
) {
    val progressState = viewModel.disciplineProgress.collectAsState()
    val progressMap = progressState.value

    val domainList = listOf(
        DomainMetric("CS & IT", progressMap["CS & IT"] ?: 0.72f, "7/10 Mastered", PurpleNeon, "Algorithms, Data Structures"),
        DomainMetric("Circuits", progressMap["Circuits"] ?: 0.20f, "2/8 Mastered", CyanNeon, "Gates, Logic minimization"),
        DomainMetric("Mechanical & Civil", progressMap["Mechanical & Civil"] ?: 0.10f, "1/6 Mastered", LimeGreen, "Thermodynamics, Structural Analysis"),
        DomainMetric("Robotics", progressMap["Robotics"] ?: 0.45f, "2/5 Mastered", MagentaNeon, "Kinematics, Path planning")
    )

    val averageMastery = (domainList.map { it.progress }.average() * 100).toInt()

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
            // Header Custom TopBar
            TopAppBar(
                title = {
                    Text(
                        text = "Domain Progress",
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

            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(24.dp),
                verticalArrangement = Arrangement.spacedBy(20.dp)
            ) {
                // Intro text
                Text(
                    text = "Track your learning journey across key engineering domains. Master algorithms to level up.",
                    fontSize = 14.sp,
                    color = TextGray,
                    lineHeight = 20.sp
                )

                // Stats summary
                ArgovisumCard(borderColor = PurpleNeon) {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(16.dp),
                        horizontalArrangement = Arrangement.SpaceAround,
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        DomainStat(label = "Overall Mastery", value = "$averageMastery%")
                        Divider(modifier = Modifier.height(40.dp).width(1.dp), color = TextDarkGray)
                        DomainStat(label = "Active Domain", value = "CS & IT")
                    }
                }

                Spacer(modifier = Modifier.height(10.dp))

                // Progress List
                Text(
                    text = "SPECIFIC DISCIPLINE METRICS",
                    fontSize = 12.sp,
                    color = TextDarkGray,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 0.5.sp
                )

                domainList.forEach { metric ->
                    DomainMetricRow(metric = metric)
                }
            }
        }
    }
}

@Composable
private fun DomainStat(label: String, value: String) {
    Column(horizontalAlignment = Alignment.CenterHorizontally) {
        Text(text = label, fontSize = 11.sp, color = TextGray)
        Spacer(modifier = Modifier.height(4.dp))
        Text(text = value, fontSize = 20.sp, fontWeight = FontWeight.Bold, color = TextWhite)
    }
}

@Composable
private fun DomainMetricRow(metric: DomainMetric) {
    ArgovisumCard(borderColor = metric.color) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(16.dp),
            horizontalArrangement = Arrangement.spacedBy(16.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            // Circular progress indicator
            Box(
                contentAlignment = Alignment.Center,
                modifier = Modifier.size(60.dp)
            ) {
                CircularProgressIndicator(
                    progress = metric.progress,
                    modifier = Modifier.fillMaxSize(),
                    color = metric.color,
                    strokeWidth = 6.dp,
                    trackColor = SurfaceDark
                )
                Text(
                    text = "${(metric.progress * 100).toInt()}%",
                    fontSize = 12.sp,
                    fontWeight = FontWeight.Bold,
                    color = TextWhite
                )
            }

            Column(
                modifier = Modifier.weight(1f),
                verticalArrangement = Arrangement.spacedBy(4.dp)
            ) {
                Text(
                    text = metric.name,
                    fontSize = 15.sp,
                    fontWeight = FontWeight.Bold,
                    color = TextWhite
                )
                Text(
                    text = metric.topics,
                    fontSize = 11.sp,
                    color = TextGray
                )
                Text(
                    text = metric.masteryLabel,
                    fontSize = 12.sp,
                    color = metric.color,
                    fontWeight = FontWeight.SemiBold
                )
            }
        }
    }
}

private data class DomainMetric(
    val name: String,
    val progress: Float,
    val masteryLabel: String,
    val color: Color,
    val topics: String
)
