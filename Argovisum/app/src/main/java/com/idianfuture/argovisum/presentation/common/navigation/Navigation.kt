package com.idianfuture.argovisum.presentation.common.navigation

import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Scaffold
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.navigation.NavHostController
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.navArgument
import com.idianfuture.argovisum.presentation.auth.splash.SplashScreen
import com.idianfuture.argovisum.presentation.auth.login.LoginScreen
import com.idianfuture.argovisum.presentation.auth.registration.RegistrationScreen
import com.idianfuture.argovisum.presentation.auth.onboarding.OnboardingScreen
import com.idianfuture.argovisum.presentation.dashboard.home.HomeScreen
import com.idianfuture.argovisum.presentation.dashboard.welcome.WelcomeScreen
import com.idianfuture.argovisum.presentation.profile.domains.ProfileDomainsScreen
import com.idianfuture.argovisum.presentation.profile.trophy.TrophyRoomScreen
import com.idianfuture.argovisum.presentation.profile.stats.UserStatsScreen
import com.idianfuture.argovisum.presentation.algorithms.details.AlgorithmDetailsScreen
import com.idianfuture.argovisum.presentation.algorithms.selection.AlgorithmSelectionScreen
import com.idianfuture.argovisum.presentation.visualizer.comparisons.AlgorithmComparisonScreen
import com.idianfuture.argovisum.presentation.visualizer.ARVisualizerScreen
import com.idianfuture.argovisum.presentation.visualizer.sandbox.CodeSandboxScreen
import com.idianfuture.argovisum.presentation.visualizer.code_tracer.CodeTracerScreen
import com.idianfuture.argovisum.presentation.visualizer.formula_overlay.FormulaOverlayScreen
import com.idianfuture.argovisum.presentation.visualizer.telemetry.DiagnosticsScreen
import com.idianfuture.argovisum.presentation.quiz.arena.QuizArenaScreen
import com.idianfuture.argovisum.presentation.quiz.results.QuizResultsScreen
import com.idianfuture.argovisum.presentation.quiz.feedback.QuizFeedbackScreen
import com.idianfuture.argovisum.presentation.leaderboard.rankings.LeaderboardScreen
import com.idianfuture.argovisum.presentation.session.summary.SessionSummaryScreen
import com.idianfuture.argovisum.presentation.session.farewell.FarewellScreen
import com.idianfuture.argovisum.presentation.common.ui.ArgovisumBottomNavigation
import com.idianfuture.argovisum.presentation.profile.achievements.AchievementsScreen

@Composable
fun AppNavigation(navController: NavHostController) {
    val navBackStackEntry by navController.currentBackStackEntryAsState()
    val currentRoute = navBackStackEntry?.destination?.route

    val tabRoutes = listOf(
        Route.Home.route,
        Route.AlgorithmSelection.route,
        Route.ARVisualizer.route,
        Route.Leaderboard.route,
        Route.ProfileDomains.route
    )

    val showBottomBar = currentRoute in tabRoutes

    Scaffold(
        bottomBar = {
            if (showBottomBar) {
                ArgovisumBottomNavigation(
                    currentRoute = currentRoute,
                    onTabSelected = { tab ->
                        navController.navigate(tab.route) {
                            popUpTo(Route.Home.route) {
                                saveState = true
                            }
                            launchSingleTop = true
                            restoreState = true
                        }
                    }
                )
            }
        }
    ) { innerPadding ->
        NavHost(
            navController = navController,
            startDestination = Route.Splash.route,
            modifier = Modifier.padding(innerPadding)
        ) {
            // Auth Routes
            composable(Route.Splash.route) {
                SplashScreen(navController)
            }

            composable(Route.Login.route) {
                LoginScreen(navController)
            }

            composable(Route.Registration.route) {
                RegistrationScreen(navController)
            }

            composable(Route.Onboarding.route) {
                OnboardingScreen(navController)
            }

            // Dashboard Routes
            composable(Route.Home.route) {
                HomeScreen(navController)
            }

            composable(Route.Welcome.route) {
                WelcomeScreen(navController)
            }

            composable(Route.Dashboard.route) {
                HomeScreen(navController)
            }

            // Profile Routes
            composable(Route.ProfileSetup.route) {
                WelcomeScreen(navController)
            }

            composable(Route.ProfileDomains.route) {
                ProfileDomainsScreen(navController)
            }

            composable(Route.TrophyRoom.route) {
                TrophyRoomScreen(navController)
            }

            composable(Route.UserStats.route) {
                UserStatsScreen(navController)
            }

            composable(Route.Achievements.route) {
                AchievementsScreen(navController)
            }

            // Algorithm Routes
            composable(Route.AlgorithmSelection.route) {
                AlgorithmSelectionScreen(navController)
            }

            composable(
                route = Route.AlgorithmDetails.route,
                arguments = listOf(navArgument("algorithmId") { type = NavType.StringType; defaultValue = "quick_sort" })
            ) { backStackEntry ->
                val algorithmId = backStackEntry.arguments?.getString("algorithmId")
                AlgorithmDetailsScreen(navController, algorithmId)
            }

            // Visualizer Routes
            composable(
                route = Route.ARVisualizer.route,
                arguments = listOf(navArgument("algorithmId") { type = NavType.StringType; defaultValue = "quick_sort" })
            ) { backStackEntry ->
                val algorithmId = backStackEntry.arguments?.getString("algorithmId")
                ARVisualizerScreen(navController, algorithmId)
            }

            composable(Route.AlgorithmComparison.route) {
                AlgorithmComparisonScreen(navController)
            }

            composable(
                route = Route.CodeSandbox.route,
                arguments = listOf(navArgument("algorithmId") { type = NavType.StringType; defaultValue = "quick_sort" })
            ) { backStackEntry ->
                val algorithmId = backStackEntry.arguments?.getString("algorithmId")
                CodeSandboxScreen(navController, algorithmId)
            }

            composable(
                route = Route.CodeTracer.route,
                arguments = listOf(navArgument("algorithmId") { type = NavType.StringType; defaultValue = "quick_sort" })
            ) { backStackEntry ->
                val algorithmId = backStackEntry.arguments?.getString("algorithmId")
                CodeTracerScreen(navController, algorithmId)
            }

            // Quiz Routes
            composable(
                route = Route.QuizArena.route,
                arguments = listOf(navArgument("algorithmId") { type = NavType.StringType; defaultValue = "quick_sort" })
            ) { backStackEntry ->
                val algorithmId = backStackEntry.arguments?.getString("algorithmId")
                QuizArenaScreen(navController, algorithmId)
            }

            composable(
                route = Route.QuizResults.route,
                arguments = listOf(navArgument("algorithmId") { type = NavType.StringType; defaultValue = "quick_sort" })
            ) { backStackEntry ->
                val algorithmId = backStackEntry.arguments?.getString("algorithmId")
                QuizResultsScreen(navController, algorithmId)
            }

            // Leaderboard Routes
            composable(Route.Leaderboard.route) {
                LeaderboardScreen(navController)
            }

            // Session Routes
            composable(Route.SessionSummary.route) {
                SessionSummaryScreen(navController)
            }

            composable(Route.Farewell.route) {
                FarewellScreen(navController)
            }

            // Extra Visualizer Tools
            composable(Route.FormulaOverlay.route) {
                FormulaOverlayScreen(navController)
            }

            composable(Route.Diagnostics.route) {
                DiagnosticsScreen(navController)
            }

            // Quiz Feedback
            composable(
                route = Route.QuizFeedback.route,
                arguments = listOf(navArgument("algorithmId") { type = NavType.StringType; defaultValue = "quick_sort" })
            ) { backStackEntry ->
                QuizFeedbackScreen(navController)
            }
        }
    }
}

