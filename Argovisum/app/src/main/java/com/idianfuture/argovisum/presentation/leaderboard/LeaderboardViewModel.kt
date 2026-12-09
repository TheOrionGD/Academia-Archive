package com.idianfuture.argovisum.presentation.leaderboard

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.idianfuture.argovisum.domain.models.LeaderboardEntry
import com.idianfuture.argovisum.domain.usecase.GetLeaderboardUseCase
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class LeaderboardViewModel @Inject constructor(
    private val getLeaderboardUseCase: GetLeaderboardUseCase
) : ViewModel() {

    private val _leaderboardEntries = MutableStateFlow<List<LeaderboardEntry>>(emptyList())
    val leaderboardEntries: StateFlow<List<LeaderboardEntry>> = _leaderboardEntries.asStateFlow()

    private val _selectedTimeRange = MutableStateFlow("Weekly")
    val selectedTimeRange: StateFlow<String> = _selectedTimeRange.asStateFlow()

    private val _selectedDomain = MutableStateFlow("CS & IT")
    val selectedDomain: StateFlow<String> = _selectedDomain.asStateFlow()

    private val _isLoading = MutableStateFlow(false)
    val isLoading: StateFlow<Boolean> = _isLoading.asStateFlow()

    init {
        loadLeaderboard()
    }

    fun loadLeaderboard() {
        _isLoading.value = true
        viewModelScope.launch {
            _leaderboardEntries.value = getLeaderboardUseCase(_selectedTimeRange.value, _selectedDomain.value)
            _isLoading.value = false
        }
    }

    fun updateFilters(timeRange: String, domain: String) {
        _selectedTimeRange.value = timeRange
        _selectedDomain.value = domain
        loadLeaderboard()
    }
}
