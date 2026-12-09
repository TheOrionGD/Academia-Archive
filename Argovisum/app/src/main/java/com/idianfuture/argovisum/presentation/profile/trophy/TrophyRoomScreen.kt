package com.idianfuture.argovisum.presentation.profile.trophy

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.navigation.NavHostController
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumCard
import com.idianfuture.argovisum.ui.theme.*

import androidx.lifecycle.viewmodel.compose.viewModel
import com.idianfuture.argovisum.presentation.profile.ProfileViewModel
import com.idianfuture.argovisum.domain.models.Badge

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun TrophyRoomScreen(
    navController: NavHostController,
    viewModel: ProfileViewModel = viewModel()
) {
    val badgesState = viewModel.badges.collectAsState()
    val badges = badgesState.value.map { badge ->
        BadgeData(
            name = badge.name,
            date = badge.earnedDate ?: "Locked",
            tier = badge.tier,
            tierColor = when (badge.tier) {
                "Gold" -> GoldenYellow
                "Silver" -> SilverGray
                else -> BronzeOrange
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
            // Header
            TopAppBar(
                title = {
                    Text(
                        text = "Trophy Room",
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
                    .fillMaxSize()
                    .padding(24.dp)
            ) {
                // Trophy Intro Card
                ArgovisumCard(borderColor = GoldenYellow) {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(16.dp),
                        horizontalArrangement = Arrangement.spacedBy(16.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text(text = "🏆", fontSize = 42.sp)
                        Column {
                            Text(
                                text = "Grandmaster Showcase",
                                fontSize = 16.sp,
                                fontWeight = FontWeight.Bold,
                                color = TextWhite
                            )
                            Text(
                                text = "Earned ${badges.count { it.date != "Locked" }} algorithm badges in CS & IT and Robotics.",
                                fontSize = 12.sp,
                                color = TextGray
                            )
                        }
                    }
                }

                Spacer(modifier = Modifier.height(20.dp))

                Text(
                    text = "MY ALGORITHM BADGES",
                    fontSize = 12.sp,
                    color = TextDarkGray,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 0.5.sp,
                    modifier = Modifier.padding(bottom = 12.dp)
                )

                LazyVerticalGrid(
                    columns = GridCells.Fixed(3),
                    horizontalArrangement = Arrangement.spacedBy(12.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp),
                    modifier = Modifier.fillMaxSize()
                ) {
                    items(badges) { badge ->
                        BadgeGridItem(badge = badge)
                    }
                }
            }
        }
    }
}

@Composable
private fun BadgeGridItem(badge: BadgeData) {
    ArgovisumCard(
        borderColor = badge.tierColor,
        backgroundColor = SurfaceDark,
        modifier = Modifier
            .fillMaxWidth()
            .aspectRatio(0.85f)
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(8.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center
        ) {
            Text(
                text = when(badge.tier) {
                    "Gold" -> "⭐"
                    "Silver" -> "🌟"
                    else -> "✨"
                },
                fontSize = 28.sp
            )
            Spacer(modifier = Modifier.height(8.dp))
            Text(
                text = badge.name,
                fontSize = 11.sp,
                fontWeight = FontWeight.Bold,
                color = TextWhite,
                maxLines = 1,
                softWrap = false
            )
            Spacer(modifier = Modifier.height(4.dp))
            Text(
                text = badge.tier,
                fontSize = 10.sp,
                color = badge.tierColor,
                fontWeight = FontWeight.Bold
            )
            Spacer(modifier = Modifier.height(2.dp))
            Text(
                text = badge.date,
                fontSize = 8.sp,
                color = TextGray
            )
        }
    }
}

private data class BadgeData(
    val name: String,
    val date: String,
    val tier: String,
    val tierColor: Color
)

// Tier colors defined inline to avoid clashes
private val SilverGray = Color(0xFFC0C0C0)
private val BronzeOrange = Color(0xFFCD7F32)
