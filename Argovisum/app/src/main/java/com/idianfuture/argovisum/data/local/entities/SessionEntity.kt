package com.idianfuture.argovisum.data.local.entities

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "sessions")
data class SessionEntity(
    @PrimaryKey val id: String,
    val durationMinutes: Int,
    val xpEarned: Int,
    val algorithmsLearned: String, // comma-separated
    val quizzesCompleted: Int,
    val accuracy: Int,
    val date: Long
)
