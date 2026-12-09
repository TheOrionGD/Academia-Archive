package com.idianfuture.argovisum.presentation.profile

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.idianfuture.argovisum.domain.models.Badge
import com.idianfuture.argovisum.domain.models.SessionSummary
import com.idianfuture.argovisum.domain.repository.ProfileRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class ProfileViewModel @Inject constructor(
    private val profileRepository: ProfileRepository
) : ViewModel() {

    private val _badges = MutableStateFlow<List<Badge>>(emptyList())
    val badges: StateFlow<List<Badge>> = _badges.asStateFlow()

    private val _sessions = MutableStateFlow<List<SessionSummary>>(emptyList())
    val sessions: StateFlow<List<SessionSummary>> = _sessions.asStateFlow()

    private val _disciplineProgress = MutableStateFlow<Map<String, Float>>(emptyMap())
    val disciplineProgress: StateFlow<Map<String, Float>> = _disciplineProgress.asStateFlow()

    init {
        loadProfileData()
    }

    fun loadProfileData() {
        viewModelScope.launch {
            _badges.value = profileRepository.getBadges()
            _sessions.value = profileRepository.getSessionSummaries()
            _disciplineProgress.value = profileRepository.getDisciplineProgress()
        }
    }

    fun addSession(durationMinutes: Int, xpEarned: Int, algorithmsLearned: List<String>, quizzesCompleted: Int, accuracy: Int) {
        viewModelScope.launch {
            val session = SessionSummary(
                id = "s_${System.currentTimeMillis()}",
                durationMinutes = durationMinutes,
                xpEarned = xpEarned,
                algorithmsLearned = algorithmsLearned,
                quizzesCompleted = quizzesCompleted,
                accuracy = accuracy
            )
            profileRepository.saveSessionSummary(session)
            loadProfileData()
        }
    }
}
