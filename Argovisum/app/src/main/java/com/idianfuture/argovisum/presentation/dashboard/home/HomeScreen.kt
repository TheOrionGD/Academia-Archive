package com.idianfuture.argovisum.presentation.dashboard.home

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.navigation.NavHostController
import com.idianfuture.argovisum.presentation.common.navigation.Route
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumCard
import com.idianfuture.argovisum.presentation.common.ui.NeonBadge
import com.idianfuture.argovisum.ui.theme.*

@Composable
fun HomeScreen(navController: NavHostController) {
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
            HomeHeader()

            // Welcome Section
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(24.dp),
                verticalArrangement = Arrangement.spacedBy(16.dp)
            ) {
                // Welcome Card
                ArgovisumCard(
                    borderColor = CyanNeon,
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable { }
                ) {
                    Column(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(20.dp),
                        verticalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Text(
                                text = "Welcome back, Engineer 👋",
                                fontSize = 16.sp,
                                fontWeight = FontWeight.Bold,
                                color = TextWhite
                            )
                            NeonBadge(text = "LVL 12", backgroundColor = GoldenYellow)
                        }

                        Text(
                            text = "CS & IT | 3RD YEAR | SRM UNIVERSITY",
                            fontSize = 12.sp,
                            color = TextGray,
                            fontWeight = FontWeight.Medium
                        )
                    }
                }

                // Stats Row
                Row(
                    modifier = Modifier
                        .fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    StatCard(
                        icon = "🔥",
                        label = "Streak",
                        value = "5 Days",
                        modifier = Modifier.weight(1f)
                    )
                    StatCard(
                        icon = "🏅",
                        label = "Badges",
                        value = "18",
                        modifier = Modifier.weight(1f)
                    )
                    StatCard(
                        icon = "⏱️",
                        label = "Study Time",
                        value = "24h",
                        modifier = Modifier.weight(1f)
                    )
                }

                // Domain Progress Section
                Text(
                    text = "DOMAINS PROGRESS",
                    fontSize = 12.sp,
                    color = TextDarkGray,
                    fontWeight = FontWeight.SemiBold,
                    letterSpacing = 0.5.sp
                )

                // Domain Progress Cards
                val domains = listOf(
                    DomainProgress("Circuits", 75, CyanNeon),
                    DomainProgress("Robotics", 40, MagentaNeon),
                    DomainProgress("CS & IT", 90, PurpleNeon),
                    DomainProgress("Mechanical & Civil", 10, LimeGreen)
                )

                domains.forEach { domain ->
                    DomainProgressCard(domain)
                }

                Spacer(modifier = Modifier.height(20.dp))

                // Recent Achievement
                Text(
                    text = "RECENT ACHIEVEMENT",
                    fontSize = 12.sp,
                    color = TextDarkGray,
                    fontWeight = FontWeight.SemiBold,
                    letterSpacing = 0.5.sp
                )

                ArgovisumCard(
                    borderColor = GoldenYellow,
                    backgroundColor = GoldenYellow.copy(alpha = 0.1f),
                    modifier = Modifier
                        .fillMaxWidth()
                        .clickable { }
                ) {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(16.dp),
                        horizontalArrangement = Arrangement.spacedBy(12.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text(
                            text = "⭐",
                            fontSize = 40.sp
                        )
                        Column {
                            Text(
                                text = "Quick Sort — Gold Badge",
                                fontSize = 14.sp,
                                fontWeight = FontWeight.SemiBold,
                                color = TextWhite
                            )
                            Text(
                                text = "Accuracy: 100% | Time: 48s | Earned: June 10, 2025",
                                fontSize = 12.sp,
                                color = TextGray
                            )
                        }
                    }
                }

                // Quick Actions
                Spacer(modifier = Modifier.height(20.dp))

                Text(
                    text = "QUICK ACCESS",
                    fontSize = 12.sp,
                    color = TextDarkGray,
                    fontWeight = FontWeight.SemiBold,
                    letterSpacing = 0.5.sp
                )

                Row(
                    modifier = Modifier
                        .fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    QuickActionButton(
                        icon = "🎯",
                        label = "Quiz",
                        onClick = { navController.navigate(Route.QuizArena.route) },
                        modifier = Modifier.weight(1f)
                    )
                    QuickActionButton(
                        icon = "🏆",
                        label = "Leaderboard",
                        onClick = { navController.navigate(Route.Leaderboard.route) },
                        modifier = Modifier.weight(1f)
                    )
                    QuickActionButton(
                        icon = "🎓",
                        label = "Algorithms",
                        onClick = { navController.navigate(Route.AlgorithmSelection.route) },
                        modifier = Modifier.weight(1f)
                    )
                }

                Spacer(modifier = Modifier.height(40.dp))
            }
        }
    }
}

@Composable
private fun HomeHeader() {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .background(SurfaceDark)
            .padding(horizontal = 24.dp, vertical = 16.dp),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically
    ) {
        Text(
            text = "Argovisum",
            fontSize = 20.sp,
            fontWeight = FontWeight.Bold,
            color = CyanNeon
        )

        Row(
            horizontalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            IconButton(onClick = { }) {
                Icon(
                    Icons.Default.Refresh,
                    contentDescription = "Theme",
                    tint = CyanNeon,
                    modifier = Modifier.size(24.dp)
                )
            }
            IconButton(onClick = { }) {
                Icon(
                    Icons.Default.Settings,
                    contentDescription = "Settings",
                    tint = CyanNeon,
                    modifier = Modifier.size(24.dp)
                )
            }
        }
    }
}

@Composable
private fun StatCard(
    icon: String,
    label: String,
    value: String,
    modifier: Modifier = Modifier
) {
    ArgovisumCard(
        borderColor = CyanNeon,
        modifier = modifier.clickable { }
    ) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .padding(16.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            Text(text = icon, fontSize = 28.sp)
            Text(
                text = label,
                fontSize = 11.sp,
                color = TextGray,
                fontWeight = FontWeight.Medium
            )
            Text(
                text = value,
                fontSize = 14.sp,
                fontWeight = FontWeight.Bold,
                color = TextWhite
            )
        }
    }
}

@Composable
private fun DomainProgressCard(domain: DomainProgress) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 8.dp),
        horizontalArrangement = Arrangement.spacedBy(12.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Text(text = "🔷", fontSize = 20.sp)

        Column(
            modifier = Modifier.weight(1f),
            verticalArrangement = Arrangement.spacedBy(4.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text(
                    text = domain.name,
                    fontSize = 12.sp,
                    fontWeight = FontWeight.SemiBold,
                    color = TextWhite
                )
                Text(
                    text = "${domain.progress}%",
                    fontSize = 12.sp,
                    color = domain.color,
                    fontWeight = FontWeight.Bold
                )
            }

            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(6.dp)
                    .background(SurfaceDark, androidx.compose.foundation.shape.RoundedCornerShape(3.dp))
            ) {
                Box(
                    modifier = Modifier
                        .fillMaxHeight()
                        .fillMaxWidth(domain.progress / 100f)
                        .background(domain.color, androidx.compose.foundation.shape.RoundedCornerShape(3.dp))
                )
            }
        }
    }
}

@Composable
private fun QuickActionButton(
    icon: String,
    label: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    Box(
        modifier = modifier
            .height(100.dp)
            .background(SurfaceDark, androidx.compose.foundation.shape.RoundedCornerShape(12.dp))
            .border(1.dp, CyanNeon.copy(alpha = 0.3f), androidx.compose.foundation.shape.RoundedCornerShape(12.dp))
            .clickable(onClick = onClick),
        contentAlignment = Alignment.Center
    ) {
        Column(
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center
        ) {
            Text(text = icon, fontSize = 32.sp)
            Spacer(modifier = Modifier.height(4.dp))
            Text(
                text = label,
                fontSize = 12.sp,
                fontWeight = FontWeight.SemiBold,
                color = TextWhite
            )
        }
    }
}

private data class DomainProgress(
    val name: String,
    val progress: Int,
    val color: Color
)

