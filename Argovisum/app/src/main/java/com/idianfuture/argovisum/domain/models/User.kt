package com.idianfuture.argovisum.domain.models

data class User(
    val id: String,
    val username: String,
    val email: String,
    val level: Int,
    val xp: Int,
    val streakDays: Int,
    val enrolledDomains: List<String>
)
