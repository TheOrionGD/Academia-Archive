package com.idianfuture.argovisum.presentation.auth

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.idianfuture.argovisum.domain.models.User
import com.idianfuture.argovisum.domain.repository.AuthRepository
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

import dagger.hilt.android.lifecycle.HiltViewModel
import javax.inject.Inject

@HiltViewModel
class AuthViewModel @Inject constructor(
    private val authRepository: AuthRepository
) : ViewModel() {

    private val _currentUser = MutableStateFlow<User?>(null)
    val currentUser: StateFlow<User?> = _currentUser.asStateFlow()

    private val _isLoading = MutableStateFlow(false)
    val isLoading: StateFlow<Boolean> = _isLoading.asStateFlow()

    private val _authError = MutableStateFlow<String?>(null)
    val authError: StateFlow<String?> = _authError.asStateFlow()

    init {
        checkCurrentUser()
    }

    private fun checkCurrentUser() {
        viewModelScope.launch {
            _currentUser.value = authRepository.getCurrentUser()
        }
    }

    fun login(email: String, password: String, onSuccess: () -> Unit) {
        _isLoading.value = true
        _authError.value = null
        viewModelScope.launch {
            val result = authRepository.login(email, password)
            _isLoading.value = false
            if (result.isSuccess) {
                _currentUser.value = result.getOrNull()
                onSuccess()
            } else {
                _authError.value = result.exceptionOrNull()?.message ?: "Login failed"
            }
        }
    }

    fun register(username: String, email: String, password: String, onSuccess: () -> Unit) {
        _isLoading.value = true
        _authError.value = null
        viewModelScope.launch {
            val result = authRepository.register(username, email, password)
            _isLoading.value = false
            if (result.isSuccess) {
                _currentUser.value = result.getOrNull()
                onSuccess()
            } else {
                _authError.value = result.exceptionOrNull()?.message ?: "Registration failed"
            }
        }
    }

    fun logout(onSuccess: () -> Unit) {
        viewModelScope.launch {
            authRepository.logout()
            _currentUser.value = null
            onSuccess()
        }
    }

    fun completeOnboarding(enrolledDomains: List<String>, dailyGoalMinutes: Int, onSuccess: () -> Unit) {
        _isLoading.value = true
        _authError.value = null
        viewModelScope.launch {
            val result = authRepository.completeOnboarding(enrolledDomains, dailyGoalMinutes)
            _isLoading.value = false
            if (result.isSuccess) {
                checkCurrentUser()
                onSuccess()
            } else {
                _authError.value = result.exceptionOrNull()?.message ?: "Onboarding update failed"
            }
        }
    }
}
