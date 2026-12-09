package com.idianfuture.argovisum.presentation.profile.achievements

import androidx.compose.animation.core.*
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.scale
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.navigation.NavHostController
import com.idianfuture.argovisum.domain.models.Badge
import com.idianfuture.argovisum.presentation.profile.ProfileViewModel

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AchievementsScreen(
    navController: NavHostController,
    viewModel: ProfileViewModel = hiltViewModel()
) {
    val badges by viewModel.badges.collectAsState()

    val bgGradient = Brush.verticalGradient(
        colors = listOf(Color(0xFF0A0F1E), Color(0xFF0D1B2A), Color(0xFF1A1035))
    )

    Scaffold(
        topBar = {
            TopAppBar(
                title = {
                    Text(
                        "Achievements",
                        fontWeight = FontWeight.Bold,
                        color = Color.White,
                        fontSize = 22.sp
                    )
                },
                navigationIcon = {
                    IconButton(onClick = { navController.popBackStack() }) {
                        Icon(Icons.Default.ArrowBack, contentDescription = "Back", tint = Color.White)
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = Color.Transparent)
            )
        },
        containerColor = Color.Transparent
    ) { paddingValues ->
        Box(
            modifier = Modifier
                .fillMaxSize()
                .background(bgGradient)
                .padding(paddingValues)
        ) {
            if (badges.isEmpty()) {
                // Loading state
                Column(
                    modifier = Modifier.fillMaxSize(),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.Center
                ) {
                    CircularProgressIndicator(color = Color(0xFF00E5FF))
                    Spacer(modifier = Modifier.height(16.dp))
                    Text("Loading achievements...", color = Color(0xFFB0BEC5))
                }
            } else {
                LazyColumn(
                    modifier = Modifier.fillMaxSize(),
                    contentPadding = PaddingValues(16.dp),
                    verticalArrangement = Arrangement.spacedBy(16.dp)
                ) {
                    item {
                        // Header stats
                        AchievementsStatsRow(badges)
                    }

                    item {
                        Text(
                            "Your Badges",
                            color = Color.White,
                            fontWeight = FontWeight.Bold,
                            fontSize = 18.sp
                        )
                    }

                    items(badges) { badge ->
                        BadgeCard(badge)
                    }
                }
            }
        }
    }
}

@Composable
private fun AchievementsStatsRow(badges: List<Badge>) {
    val gold = badges.count { it.tier.equals("gold", ignoreCase = true) }
    val silver = badges.count { it.tier.equals("silver", ignoreCase = true) }
    val bronze = badges.count { it.tier.equals("bronze", ignoreCase = true) }

    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        TierStatCard(
            modifier = Modifier.weight(1f),
            count = gold,
            tier = "Gold",
            color = Color(0xFFFFD700)
        )
        TierStatCard(
            modifier = Modifier.weight(1f),
            count = silver,
            tier = "Silver",
            color = Color(0xFFC0C0C0)
        )
        TierStatCard(
            modifier = Modifier.weight(1f),
            count = bronze,
            tier = "Bronze",
            color = Color(0xFFCD7F32)
        )
    }
}

@Composable
private fun TierStatCard(modifier: Modifier = Modifier, count: Int, tier: String, color: Color) {
    Card(
        modifier = modifier,
        shape = RoundedCornerShape(12.dp),
        colors = CardDefaults.cardColors(containerColor = Color(0xFF1E2D40))
    ) {
        Column(
            modifier = Modifier.padding(12.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(count.toString(), color = color, fontWeight = FontWeight.ExtraBold, fontSize = 24.sp)
            Text(tier, color = Color(0xFF90A4AE), fontSize = 12.sp)
        }
    }
}

@Composable
private fun BadgeCard(badge: Badge) {
    val pulseAnim = rememberInfiniteTransition(label = "pulse")
    val scale by pulseAnim.animateFloat(
        initialValue = 1f,
        targetValue = 1.05f,
        animationSpec = infiniteRepeatable(
            animation = tween(1000, easing = EaseInOut),
            repeatMode = RepeatMode.Reverse
        ),
        label = "badgeScale"
    )

    val tierColor = when (badge.tier.lowercase()) {
        "gold" -> Color(0xFFFFD700)
        "silver" -> Color(0xFFC0C0C0)
        "bronze" -> Color(0xFFCD7F32)
        else -> Color(0xFF00E5FF)
    }

    Card(
        modifier = Modifier
            .fillMaxWidth()
            .border(1.dp, tierColor.copy(alpha = 0.4f), RoundedCornerShape(16.dp)),
        shape = RoundedCornerShape(16.dp),
        colors = CardDefaults.cardColors(containerColor = Color(0xFF1A2840))
    ) {
        Row(
            modifier = Modifier.padding(16.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            // Badge Icon placeholder
            Box(
                modifier = Modifier
                    .size(56.dp)
                    .scale(if (badge.earnedDate != null) scale else 1f)
                    .clip(CircleShape)
                    .background(
                        Brush.radialGradient(
                            colors = listOf(tierColor.copy(alpha = 0.3f), Color.Transparent)
                        )
                    )
                    .border(2.dp, tierColor, CircleShape),
                contentAlignment = Alignment.Center
            ) {
                Icon(
                    imageVector = when (badge.tier.lowercase()) {
                        "gold" -> Icons.Default.EmojiEvents
                        "silver" -> Icons.Default.Star
                        else -> Icons.Default.MilitaryTech
                    },
                    contentDescription = badge.name,
                    tint = tierColor,
                    modifier = Modifier.size(28.dp)
                )
            }

            Spacer(modifier = Modifier.width(16.dp))

            Column(modifier = Modifier.weight(1f)) {
                Text(badge.name, color = Color.White, fontWeight = FontWeight.Bold, fontSize = 16.sp)
                Text(badge.description, color = Color(0xFF90A4AE), fontSize = 13.sp)
                if (badge.earnedDate != null) {
                    Spacer(modifier = Modifier.height(4.dp))
                    Text(
                        "Earned: ${badge.earnedDate}",
                        color = tierColor.copy(alpha = 0.8f),
                        fontSize = 11.sp,
                        fontWeight = FontWeight.Medium
                    )
                }
            }

            if (badge.earnedDate == null) {
                Icon(Icons.Default.Lock, contentDescription = "Locked", tint = Color(0xFF546E7A))
            } else {
                Icon(Icons.Default.CheckCircle, contentDescription = "Earned", tint = tierColor)
            }
        }
    }
}
