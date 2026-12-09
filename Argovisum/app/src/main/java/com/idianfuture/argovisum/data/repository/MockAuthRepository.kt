package com.idianfuture.argovisum.data.repository

import com.idianfuture.argovisum.domain.models.User
import com.idianfuture.argovisum.domain.repository.AuthRepository
import kotlinx.coroutines.delay

class MockAuthRepository : AuthRepository {
    private var currentUser: User? = User(
        id = "user_123",
        username = "AlgoMaster",
        email = "algomaster@argovisum.com",
        level = 8,
        xp = 4850,
        streakDays = 12,
        enrolledDomains = listOf("CS & IT", "Robotics")
    )

    override suspend fun login(email: String, password: String): Result<User> {
        delay(1000) // Simulating network latency
        val user = User(
            id = "user_123",
            username = email.substringBefore("@"),
            email = email,
            level = 8,
            xp = 4850,
            streakDays = 12,
            enrolledDomains = listOf("CS & IT", "Robotics")
        )
        currentUser = user
        return Result.success(user)
    }

    override suspend fun register(username: String, email: String, password: String): Result<User> {
        delay(1000)
        val user = User(
            id = "user_123",
            username = username,
            email = email,
            level = 1,
            xp = 0,
            streakDays = 0,
            enrolledDomains = emptyList()
        )
        currentUser = user
        return Result.success(user)
    }

    override suspend fun logout(): Result<Unit> {
        currentUser = null
        return Result.success(Unit)
    }

    override suspend fun getCurrentUser(): User? {
        return currentUser
    }

    override suspend fun completeOnboarding(enrolledDomains: List<String>, dailyGoalMinutes: Int): Result<Unit> {
        currentUser = currentUser?.copy(enrolledDomains = enrolledDomains)
        return Result.success(Unit)
    }
}
