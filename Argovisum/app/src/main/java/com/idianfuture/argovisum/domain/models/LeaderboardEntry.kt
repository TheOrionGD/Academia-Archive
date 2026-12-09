package com.idianfuture.argovisum.domain.models

data class LeaderboardEntry(
    val rank: Int,
    val username: String,
    val xp: Int,
    val studyDurationMinutes: Int,
    val avatarEmoji: String
)
