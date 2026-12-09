package com.idianfuture.argovisum.presentation.common.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.List
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Person
import androidx.compose.material.icons.filled.Star
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.idianfuture.argovisum.presentation.common.navigation.Route
import com.idianfuture.argovisum.ui.theme.*

enum class BottomTab(val route: String, val label: String, val icon: ImageVector, val color: Color) {
    Home(Route.Home.route, "Home", Icons.Default.Home, CyanNeon),
    Algorithms(Route.AlgorithmSelection.route, "Algorithms", Icons.Default.List, MagentaNeon),
    Visualizer("ar_visualizer/quick_sort", "Labs", Icons.Default.PlayArrow, PurpleNeon),
    Leaderboard(Route.Leaderboard.route, "Ranks", Icons.Default.Star, GoldenYellow),
    Profile(Route.ProfileDomains.route, "Profile", Icons.Default.Person, LimeGreen)
}

@Composable
fun ArgovisumBottomNavigation(
    currentRoute: String?,
    onTabSelected: (BottomTab) -> Unit,
    modifier: Modifier = Modifier
) {
    NavigationBar(
        modifier = modifier
            .fillMaxWidth()
            .height(80.dp)
            .background(SurfaceDark)
            .border(
                width = 1.dp,
                color = CyanNeon.copy(alpha = 0.15f),
                shape = RoundedCornerShape(topStart = 16.dp, topEnd = 16.dp)
            ),
        containerColor = SurfaceDark,
        tonalElevation = 8.dp
    ) {
        BottomTab.values().forEach { tab ->
            val isSelected = if (tab == BottomTab.Visualizer) {
                currentRoute?.startsWith("ar_visualizer") == true
            } else {
                currentRoute == tab.route
            }

            NavigationBarItem(
                selected = isSelected,
                onClick = { onTabSelected(tab) },
                icon = {
                    Icon(
                        imageVector = tab.icon,
                        contentDescription = tab.label,
                        tint = if (isSelected) tab.color else TextGray,
                        modifier = Modifier.size(26.dp)
                    )
                },
                label = {
                    Text(
                        text = tab.label,
                        color = if (isSelected) tab.color else TextGray,
                        fontSize = 11.sp,
                        fontWeight = if (isSelected) androidx.compose.ui.text.font.FontWeight.Bold else androidx.compose.ui.text.font.FontWeight.Medium
                    )
                },
                colors = NavigationBarItemDefaults.colors(
                    indicatorColor = tab.color.copy(alpha = 0.1f)
                )
            )
        }
    }
}
