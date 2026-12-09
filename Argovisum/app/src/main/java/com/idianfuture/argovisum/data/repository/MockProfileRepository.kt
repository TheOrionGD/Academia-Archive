package com.idianfuture.argovisum.data.repository

import com.idianfuture.argovisum.domain.models.Badge
import com.idianfuture.argovisum.domain.models.SessionSummary
import com.idianfuture.argovisum.domain.repository.ProfileRepository

class MockProfileRepository : ProfileRepository {
    private val badges = listOf(
        Badge("b_1", "Quick Sort Master", "Visualize Quick Sort with 100% telemetry verification", "Gold", "2026-06-12"),
        Badge("b_2", "Dijkstra Explorer", "Find shortest path in 3D graph environments", "Silver", "2026-06-15"),
        Badge("b_3", "Binary Search Wizard", "Solve binary search challenge under 60 seconds", "Bronze", "2026-06-18"),
        Badge("b_4", "Sorting General", "Master all primary sorting paradigms", "Gold", null),
        Badge("b_5", "Dynamic Explorer", "Construct knapsack DP table without errors", "Silver", null)
    )

    private val sessionSummaries = mutableListOf(
        SessionSummary("s_1", 45, 150, listOf("quick_sort", "bubble_sort"), 3, 90),
        SessionSummary("s_2", 30, 100, listOf("binary_search"), 2, 85),
        SessionSummary("s_3", 60, 220, listOf("dijkstra", "bfs"), 4, 95)
    )

    override suspend fun getBadges(): List<Badge> {
        return badges
    }

    override suspend fun getSessionSummaries(): List<SessionSummary> {
        return sessionSummaries
    }

    override suspend fun saveSessionSummary(summary: SessionSummary): Result<Unit> {
        sessionSummaries.add(summary)
        return Result.success(Unit)
    }

    override suspend fun getDisciplineProgress(): Map<String, Float> {
        return mapOf(
            "CS & IT" to 0.72f,
            "Robotics" to 0.45f,
            "Circuits" to 0.20f,
            "Mechanical & Civil" to 0.10f
        )
    }
}
