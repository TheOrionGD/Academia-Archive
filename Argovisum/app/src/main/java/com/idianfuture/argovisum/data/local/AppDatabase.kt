package com.idianfuture.argovisum.data.local

import androidx.room.Database
import androidx.room.RoomDatabase
import com.idianfuture.argovisum.data.local.dao.BadgeDao
import com.idianfuture.argovisum.data.local.dao.SessionDao
import com.idianfuture.argovisum.data.local.dao.UserDao
import com.idianfuture.argovisum.data.local.entities.BadgeEntity
import com.idianfuture.argovisum.data.local.entities.SessionEntity
import com.idianfuture.argovisum.data.local.entities.UserEntity

@Database(
    entities = [UserEntity::class, BadgeEntity::class, SessionEntity::class],
    version = 1,
    exportSchema = false
)
abstract class AppDatabase : RoomDatabase() {
    abstract fun userDao(): UserDao
    abstract fun badgeDao(): BadgeDao
    abstract fun sessionDao(): SessionDao
}
