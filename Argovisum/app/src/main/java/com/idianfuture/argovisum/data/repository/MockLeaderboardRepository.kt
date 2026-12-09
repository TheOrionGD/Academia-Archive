package com.idianfuture.argovisum.data.repository

import com.idianfuture.argovisum.domain.models.LeaderboardEntry
import com.idianfuture.argovisum.domain.repository.LeaderboardRepository

class MockLeaderboardRepository : LeaderboardRepository {
    override suspend fun getLeaderboard(timeRange: String, domain: String): List<LeaderboardEntry> {
        val multiplier = when (timeRange) {
            "Weekly" -> 1
            "Monthly" -> 4
            else -> 12
        }

        return listOf(
            LeaderboardEntry(1, "AlgoMaster", 4850 * multiplier, 320 * multiplier, "👨‍💻"),
            LeaderboardEntry(2, "BinaryBoss", 4320 * multiplier, 280 * multiplier, "🤖"),
            LeaderboardEntry(3, "GraphGuru", 3980 * multiplier, 250 * multiplier, "🛸"),
            LeaderboardEntry(4, "TreeTraverser", 3650 * multiplier, 210 * multiplier, "🦊"),
            LeaderboardEntry(5, "SortSlayer", 3210 * multiplier, 180 * multiplier, "🐉"),
            LeaderboardEntry(6, "NullPointer", 2890 * multiplier, 150 * multiplier, "👽"),
            LeaderboardEntry(7, "RecursionReal", 2540 * multiplier, 130 * multiplier, "🌀"),
            LeaderboardEntry(8, "StackOverflow", 2120 * multiplier, 110 * multiplier, "💥")
        )
    }
}
