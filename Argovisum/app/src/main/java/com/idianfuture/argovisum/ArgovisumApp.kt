package com.idianfuture.argovisum

import android.app.Application
import dagger.hilt.android.HiltAndroidApp

import com.idianfuture.argovisum.data.sync.SyncManager
import javax.inject.Inject

@HiltAndroidApp
class ArgovisumApp : Application() {

    @Inject
    lateinit var syncManager: SyncManager

    override fun onCreate() {
        super.onCreate()
        syncManager.schedulePeriodicSync()
    }
}
