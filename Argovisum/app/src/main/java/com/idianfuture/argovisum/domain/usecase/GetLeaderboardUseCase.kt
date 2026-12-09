package com.idianfuture.argovisum.domain.usecase

import com.idianfuture.argovisum.domain.models.LeaderboardEntry
import com.idianfuture.argovisum.domain.repository.LeaderboardRepository
import javax.inject.Inject

class GetLeaderboardUseCase @Inject constructor(private val repository: LeaderboardRepository) {
    suspend operator fun invoke(timeRange: String, domain: String): List<LeaderboardEntry> {
        return repository.getLeaderboard(timeRange, domain)
    }
}
