package com.idianfuture.argovisum.domain.repository

import com.idianfuture.argovisum.domain.models.Badge
import com.idianfuture.argovisum.domain.models.SessionSummary

interface ProfileRepository {
    suspend fun getBadges(): List<Badge>
    suspend fun getSessionSummaries(): List<SessionSummary>
    suspend fun saveSessionSummary(summary: SessionSummary): Result<Unit>
    suspend fun getDisciplineProgress(): Map<String, Float>
}
