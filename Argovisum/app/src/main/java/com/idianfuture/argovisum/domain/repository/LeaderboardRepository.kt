package com.idianfuture.argovisum.domain.repository

import com.idianfuture.argovisum.domain.models.LeaderboardEntry

interface LeaderboardRepository {
    suspend fun getLeaderboard(timeRange: String, domain: String): List<LeaderboardEntry>
}
