package com.idianfuture.argovisum.data.remote.dto

import com.google.gson.annotations.SerializedName

data class QuizDto(
    @SerializedName("_id") val id: String,
    val algorithmId: String,
    val question: String,
    val options: List<String>,
    val correctOptionIndex: Int,
    val explanation: String
)

data class SubmitQuizRequest(
    val algorithmId: String,
    val score: Int,
    val totalQuestions: Int
)

data class SubmitQuizResponse(
    val success: Boolean,
    val earnedBadge: BadgeDto?,
    val xpAwarded: Int
)

data class BadgeDto(
    @SerializedName("_id") val id: String,
    val name: String,
    val description: String,
    val imageUrl: String,
    val tier: String,
    val earnedDate: String?
)
