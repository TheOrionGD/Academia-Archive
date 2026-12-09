package com.idianfuture.argovisum.data.local.dao

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import com.idianfuture.argovisum.data.local.entities.BadgeEntity

@Dao
interface BadgeDao {
    @Query("SELECT * FROM badges")
    suspend fun getAllBadges(): List<BadgeEntity>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertBadges(badges: List<BadgeEntity>)

    @Query("DELETE FROM badges")
    suspend fun clearBadges()
}
