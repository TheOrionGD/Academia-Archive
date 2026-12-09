package com.idianfuture.argovisum.data.remote.dto

import com.google.gson.annotations.SerializedName

data class LoginRequest(
    val email: String,
    val passwordHash: String
)

data class RegisterRequest(
    val username: String,
    val email: String,
    val passwordHash: String
)

data class AuthResponse(
    val token: String,
    val user: UserDto
)

data class UserDto(
    @SerializedName("_id") val id: String,
    val username: String,
    val email: String,
    val totalXp: Int,
    val studyTimeMinutes: Int,
    val level: Int,
    val enrolledDomains: List<String>
)

data class OnboardingRequest(
    val enrolledDomains: List<String>,
    val dailyGoalMinutes: Int
)

data class OnboardingResponse(
    val success: Boolean
)
