package com.idianfuture.argovisum.data.local.entities

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "badges")
data class BadgeEntity(
    @PrimaryKey val id: String,
    val name: String,
    val description: String,
    val imageUrl: String,
    val tier: String, // e.g. "Gold", "Silver", "Bronze"
    val earnedDate: String?
)
