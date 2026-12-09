package com.idianfuture.argovisum.data.repository

import com.idianfuture.argovisum.data.local.TokenManager
import com.idianfuture.argovisum.data.local.dao.UserDao
import com.idianfuture.argovisum.data.local.entities.UserEntity
import com.idianfuture.argovisum.data.remote.api.AuthApiService
import com.idianfuture.argovisum.data.remote.api.UserApiService
import com.idianfuture.argovisum.data.remote.dto.LoginRequest
import com.idianfuture.argovisum.data.remote.dto.OnboardingRequest
import com.idianfuture.argovisum.data.remote.dto.RegisterRequest
import com.idianfuture.argovisum.domain.models.User
import com.idianfuture.argovisum.domain.repository.AuthRepository
import javax.inject.Inject

class AuthRepositoryImpl @Inject constructor(
    private val authApiService: AuthApiService,
    private val userApiService: UserApiService,
    private val userDao: UserDao,
    private val tokenManager: TokenManager
) : AuthRepository {

    override suspend fun login(email: String, password: String): Result<User> {
        return try {
            val response = authApiService.login(LoginRequest(email, password))
            tokenManager.saveToken(response.token)
            val userEntity = UserEntity(
                id = response.user.id,
                username = response.user.username,
                email = response.user.email,
                enrolledDomains = response.user.enrolledDomains.joinToString(","),
                totalXp = response.user.totalXp,
                studyTimeMinutes = response.user.studyTimeMinutes,
                level = response.user.level
            )
            userDao.insertUser(userEntity)
            Result.success(mapEntityToUser(userEntity))
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    override suspend fun register(username: String, email: String, password: String): Result<User> {
        return try {
            val response = authApiService.register(RegisterRequest(username, email, password))
            tokenManager.saveToken(response.token)
            val userEntity = UserEntity(
                id = response.user.id,
                username = response.user.username,
                email = response.user.email,
                enrolledDomains = response.user.enrolledDomains.joinToString(","),
                totalXp = response.user.totalXp,
                studyTimeMinutes = response.user.studyTimeMinutes,
                level = response.user.level
            )
            userDao.insertUser(userEntity)
            Result.success(mapEntityToUser(userEntity))
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    override suspend fun logout(): Result<Unit> {
        tokenManager.clearToken()
        userDao.clearUser()
        return Result.success(Unit)
    }

    override suspend fun getCurrentUser(): User? {
        val entity = userDao.getUser() ?: return null
        return mapEntityToUser(entity)
    }

    override suspend fun completeOnboarding(enrolledDomains: List<String>, dailyGoalMinutes: Int): Result<Unit> {
        return try {
            userApiService.completeOnboarding(OnboardingRequest(enrolledDomains, dailyGoalMinutes))
            val user = userDao.getUser()
            if (user != null) {
                val updated = user.copy(enrolledDomains = enrolledDomains.joinToString(","))
                userDao.insertUser(updated)
            }
            Result.success(Unit)
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    private fun mapEntityToUser(entity: UserEntity): User {
        return User(
            id = entity.id,
            username = entity.username,
            email = entity.email,
            level = entity.level,
            xp = entity.totalXp,
            streakDays = 0,
            enrolledDomains = entity.enrolledDomains.split(",").filter { it.isNotEmpty() }
        )
    }
}
