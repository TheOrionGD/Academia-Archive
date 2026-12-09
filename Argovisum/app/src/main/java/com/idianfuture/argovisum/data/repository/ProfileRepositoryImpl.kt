package com.idianfuture.argovisum.data.repository

import com.idianfuture.argovisum.data.local.dao.BadgeDao
import com.idianfuture.argovisum.data.local.dao.SessionDao
import com.idianfuture.argovisum.data.local.entities.SessionEntity
import com.idianfuture.argovisum.data.remote.api.UserApiService
import com.idianfuture.argovisum.domain.models.Badge
import com.idianfuture.argovisum.domain.models.SessionSummary
import com.idianfuture.argovisum.domain.repository.ProfileRepository
import javax.inject.Inject

class ProfileRepositoryImpl @Inject constructor(
    private val userApiService: UserApiService,
    private val badgeDao: BadgeDao,
    private val sessionDao: SessionDao
) : ProfileRepository {

    override suspend fun getBadges(): List<Badge> {
        return try {
            val dtoList = userApiService.getBadges()
            dtoList.map { dto ->
                Badge(
                    id = dto.id,
                    name = dto.name,
                    description = dto.description,
                    tier = dto.tier,
                    earnedDate = dto.earnedDate
                )
            }
        } catch (e: Exception) {
            MockProfileRepository().getBadges()
        }
    }

    override suspend fun getSessionSummaries(): List<SessionSummary> {
        return try {
            val sessions = sessionDao.getAllSessions()
            if (sessions.isNotEmpty()) {
                sessions.map { entity ->
                    SessionSummary(
                        id = entity.id,
                        durationMinutes = entity.durationMinutes,
                        xpEarned = entity.xpEarned,
                        algorithmsLearned = entity.algorithmsLearned.split(",").filter { it.isNotEmpty() },
                        quizzesCompleted = entity.quizzesCompleted,
                        accuracy = entity.accuracy
                    )
                }
            } else {
                val remoteSessions = userApiService.getSessions()
                val entities = remoteSessions.map {
                    SessionEntity(
                        id = it.id,
                        durationMinutes = it.durationMinutes,
                        xpEarned = it.xpEarned,
                        algorithmsLearned = it.algorithmsLearned.joinToString(","),
                        quizzesCompleted = it.quizzesCompleted,
                        accuracy = it.accuracy,
                        date = System.currentTimeMillis()
                    )
                }
                sessionDao.insertSessions(entities)
                remoteSessions
            }
        } catch (e: Exception) {
            MockProfileRepository().getSessionSummaries()
        }
    }

    override suspend fun saveSessionSummary(summary: SessionSummary): Result<Unit> {
        return try {
            userApiService.saveSession(summary)
            sessionDao.insertSession(
                SessionEntity(
                    id = summary.id,
                    durationMinutes = summary.durationMinutes,
                    xpEarned = summary.xpEarned,
                    algorithmsLearned = summary.algorithmsLearned.joinToString(","),
                    quizzesCompleted = summary.quizzesCompleted,
                    accuracy = summary.accuracy,
                    date = System.currentTimeMillis()
                )
            )
            Result.success(Unit)
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    override suspend fun getDisciplineProgress(): Map<String, Float> {
        return MockProfileRepository().getDisciplineProgress()
    }
}
