package com.idianfuture.argovisum.data.local.entities

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "users")
data class UserEntity(
    @PrimaryKey val id: String,
    val username: String,
    val email: String,
    val enrolledDomains: String, // comma-separated or JSON
    val totalXp: Int,
    val studyTimeMinutes: Int,
    val level: Int
)
