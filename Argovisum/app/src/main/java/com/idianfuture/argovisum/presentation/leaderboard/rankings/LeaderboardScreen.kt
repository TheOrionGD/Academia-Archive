package com.idianfuture.argovisum.presentation.leaderboard.rankings

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.List
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.navigation.NavHostController
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumCard
import com.idianfuture.argovisum.presentation.common.ui.NeonBadge
import com.idianfuture.argovisum.presentation.leaderboard.filters.FilterBottomSheet
import com.idianfuture.argovisum.ui.theme.*

import androidx.lifecycle.viewmodel.compose.viewModel
import com.idianfuture.argovisum.presentation.leaderboard.LeaderboardViewModel
import com.idianfuture.argovisum.domain.models.LeaderboardEntry

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun LeaderboardScreen(
    navController: NavHostController,
    viewModel: LeaderboardViewModel = viewModel()
) {
    var showFilters by remember { mutableStateOf(false) }
    val sheetState = rememberModalBottomSheetState()

    val activeTimeRangeState = viewModel.selectedTimeRange.collectAsState()
    val activeTimeRange = activeTimeRangeState.value
    val activeDomainState = viewModel.selectedDomain.collectAsState()
    val activeDomain = activeDomainState.value
    val leaderboardEntriesState = viewModel.leaderboardEntries.collectAsState()
    val leaderboardEntries = leaderboardEntriesState.value

    val leaderboardUsers = leaderboardEntries.map { entry ->
        val isCurrentUser = entry.username == "AlgoMaster"
        LeaderboardUser(
            rank = entry.rank,
            username = entry.username,
            xp = entry.xp.toString(),
            badges = if (isCurrentUser) "3" else "2",
            studyTime = "${entry.studyDurationMinutes}m",
            accentColor = when (entry.rank) {
                1 -> GoldenYellow
                2 -> MagentaNeon
                3 -> PurpleNeon
                else -> if (isCurrentUser) CyanNeon else TextWhite
            }
        )
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(DarkBG)
    ) {
        Column(
            modifier = Modifier.fillMaxSize()
        ) {
            // Header Custom TopBar
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(SurfaceDark)
                    .padding(horizontal = 24.dp, vertical = 16.dp),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Column {
                    Text(
                        text = "Global Rankings",
                        fontSize = 18.sp,
                        fontWeight = FontWeight.Bold,
                        color = TextWhite
                    )
                    Text(
                        text = "$activeDomain | $activeTimeRange",
                        fontSize = 11.sp,
                        color = CyanNeon,
                        fontWeight = FontWeight.Bold
                    )
                }

                IconButton(
                    onClick = { showFilters = true },
                    modifier = Modifier.background(SurfaceDark, RoundedCornerShape(8.dp))
                ) {
                    Icon(Icons.Default.List, contentDescription = "Filter", tint = CyanNeon)
                }
            }

            // Scrollable Content
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(24.dp)
                    .verticalScroll(rememberScrollState()),
                verticalArrangement = Arrangement.spacedBy(16.dp)
            ) {
                // Top 3 Podium Displays
                if (leaderboardUsers.isNotEmpty()) {
                    PodiumSection(
                        topUsers = leaderboardUsers.take(3)
                    )
                }

                Spacer(modifier = Modifier.height(10.dp))

                // Table Header
                Text(
                    text = "WEEKLY LEADERBOARD DETAILS",
                    fontSize = 12.sp,
                    color = TextDarkGray,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 0.5.sp
                )

                // Rankings list
                Column(
                    verticalArrangement = Arrangement.spacedBy(8.dp),
                    modifier = Modifier.fillMaxWidth()
                ) {
                    leaderboardUsers.forEach { user ->
                        RankRowItem(user = user)
                    }
                }
            }
        }

        // Bottom Sheet Filter Modal
        if (showFilters) {
            FilterBottomSheet(
                onDismissRequest = { showFilters = false },
                onApplyFilters = { time, domain ->
                    viewModel.updateFilters(time, domain)
                },
                sheetState = sheetState
            )
        }
    }
}

@Composable
private fun PodiumSection(topUsers: List<LeaderboardUser>) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .height(140.dp),
        horizontalArrangement = Arrangement.spacedBy(12.dp),
        verticalAlignment = Alignment.Bottom
    ) {
        if (topUsers.size >= 3) {
            // Rank 2 (Left)
            PodiumBar(user = topUsers[1], rank = "2", heightPercent = 0.75f, modifier = Modifier.weight(1f))
            // Rank 1 (Center)
            PodiumBar(user = topUsers[0], rank = "1", heightPercent = 1.0f, modifier = Modifier.weight(1.2f))
            // Rank 3 (Right)
            PodiumBar(user = topUsers[2], rank = "3", heightPercent = 0.6f, modifier = Modifier.weight(1f))
        }
    }
}

@Composable
private fun PodiumBar(
    user: LeaderboardUser,
    rank: String,
    heightPercent: Float,
    modifier: Modifier = Modifier
) {
    Column(
        modifier = modifier.fillMaxHeight(),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Bottom
    ) {
        Text(text = user.username, fontSize = 11.sp, color = TextWhite, fontWeight = FontWeight.Bold)
        Text(text = "${user.xp} XP", fontSize = 10.sp, color = user.accentColor, fontWeight = FontWeight.SemiBold)
        Spacer(modifier = Modifier.height(4.dp))
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .fillMaxHeight(heightPercent)
                .background(SurfaceDark, RoundedCornerShape(topStart = 8.dp, topEnd = 8.dp))
                .border(1.dp, user.accentColor.copy(alpha = 0.6f), RoundedCornerShape(topStart = 8.dp, topEnd = 8.dp)),
            contentAlignment = Alignment.Center
        ) {
            Text(text = rank, fontSize = 24.sp, fontWeight = FontWeight.Bold, color = user.accentColor)
        }
    }
}

@Composable
private fun RankRowItem(user: LeaderboardUser) {
    val isCurrentUser = user.username == "AlgoMaster"

    ArgovisumCard(
        borderColor = if (isCurrentUser) CyanNeon else TextDarkGray.copy(alpha = 0.2f),
        backgroundColor = if (isCurrentUser) SurfaceDark else SurfaceDark.copy(alpha = 0.5f)
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(14.dp),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Row(
                horizontalArrangement = Arrangement.spacedBy(12.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "#${user.rank}",
                    fontSize = 13.sp,
                    fontWeight = FontWeight.Bold,
                    color = user.accentColor
                )
                Text(
                    text = user.username,
                    fontSize = 13.sp,
                    fontWeight = if (isCurrentUser) FontWeight.Bold else FontWeight.Normal,
                    color = TextWhite
                )
            }

            Row(
                horizontalArrangement = Arrangement.spacedBy(16.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(text = "${user.xp} XP", fontSize = 12.sp, color = user.accentColor, fontWeight = FontWeight.SemiBold)
                NeonBadge(text = "${user.badges} 🏅", backgroundColor = user.accentColor.copy(alpha = 0.3f))
            }
        }
    }
}

private data class LeaderboardUser(
    val rank: Int,
    val username: String,
    val xp: String,
    val badges: String,
    val studyTime: String,
    val accentColor: Color
)
