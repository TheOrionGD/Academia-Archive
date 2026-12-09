package com.idianfuture.argovisum.data.sync

import android.content.Context
import android.util.Log
import androidx.work.CoroutineWorker
import androidx.work.WorkerParameters
import com.idianfuture.argovisum.domain.models.SessionSummary
import dagger.hilt.android.EntryPointAccessors
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

class SessionSyncWorker(
    context: Context,
    params: WorkerParameters
) : CoroutineWorker(context, params) {

    override suspend fun doWork(): Result = withContext(Dispatchers.IO) {
        val entryPoint = EntryPointAccessors.fromApplication(
            applicationContext,
            SyncEntryPoint::class.java
        )
        val database = entryPoint.appDatabase()
        val apiService = entryPoint.userApiService()
        val sessionDao = database.sessionDao()

        try {
            val unsyncedSessions = sessionDao.getAllSessions()
            if (unsyncedSessions.isEmpty()) {
                Log.d("SessionSyncWorker", "No unsynced sessions found.")
                return@withContext Result.success()
            }

            Log.d("SessionSyncWorker", "Found ${unsyncedSessions.size} unsynced sessions. Syncing...")
            for (entity in unsyncedSessions) {
                val summary = SessionSummary(
                    id = entity.id,
                    durationMinutes = entity.durationMinutes,
                    xpEarned = entity.xpEarned,
                    algorithmsLearned = entity.algorithmsLearned.split(",").filter { it.isNotEmpty() },
                    quizzesCompleted = entity.quizzesCompleted,
                    accuracy = entity.accuracy
                )
                apiService.saveSession(summary)
            }

            // Sync successful, clear the local cache to avoid duplicate uploads
            sessionDao.clearSessions()
            Log.d("SessionSyncWorker", "Sync completed successfully. Local sessions cache cleared.")
            Result.success()
        } catch (e: Exception) {
            Log.e("SessionSyncWorker", "Error during sessions synchronization", e)
            Result.retry()
        }
    }
}
