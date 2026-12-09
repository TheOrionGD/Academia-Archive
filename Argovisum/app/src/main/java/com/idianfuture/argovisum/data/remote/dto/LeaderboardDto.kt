package com.idianfuture.argovisum.data.remote.dto

import com.google.gson.annotations.SerializedName

data class LeaderboardDto(
    @SerializedName("_id") val userId: String,
    val username: String,
    val xp: Int,
    val badgesCount: Int,
    val studyTimeMinutes: Int
)
