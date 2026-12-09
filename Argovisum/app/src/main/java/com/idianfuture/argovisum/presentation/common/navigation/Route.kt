package com.idianfuture.argovisum.presentation.common.navigation

sealed class Route(val route: String) {
    // Auth Routes
    object Splash : Route("splash")
    object Login : Route("login")
    object Registration : Route("registration")
    object Onboarding : Route("onboarding")

    // Dashboard Routes
    object Dashboard : Route("dashboard")
    object Home : Route("home")
    object Welcome : Route("welcome")

    // Profile Routes
    object ProfileSetup : Route("profile_setup")
    object ProfileDomains : Route("profile_domains")
    object TrophyRoom : Route("trophy_room")
    object UserStats : Route("user_stats")
    object Achievements : Route("achievements")

    // Algorithm Routes
    object AlgorithmSelection : Route("algorithm_selection")
    object AlgorithmDetails : Route("algorithm_details/{algorithmId}")

    // Visualizer Routes
    object ARVisualizer : Route("ar_visualizer/{algorithmId}")
    object AlgorithmComparison : Route("algorithm_comparison")
    object CodeSandbox : Route("code_sandbox/{algorithmId}")
    object CodeTracer : Route("code_tracer/{algorithmId}")
    object FormulaOverlay : Route("formula_overlay")
    object Diagnostics : Route("diagnostics")

    // Quiz Routes
    object QuizArena : Route("quiz_arena/{algorithmId}")
    object QuizResults : Route("quiz_results/{algorithmId}")
    object QuizFeedback : Route("quiz_feedback/{algorithmId}")

    // Leaderboard Routes
    object Leaderboard : Route("leaderboard")

    // Session Routes
    object SessionSummary : Route("session_summary")
    object Farewell : Route("farewell")
}
