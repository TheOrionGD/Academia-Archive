package com.idianfuture.argovisum.data.sync

import com.idianfuture.argovisum.data.local.AppDatabase
import com.idianfuture.argovisum.data.remote.api.UserApiService
import dagger.hilt.EntryPoint
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent

@EntryPoint
@InstallIn(SingletonComponent::class)
interface SyncEntryPoint {
    fun appDatabase(): AppDatabase
    fun userApiService(): UserApiService
}
