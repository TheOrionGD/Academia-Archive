package com.idianfuture.argovisum.presentation.algorithms

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.idianfuture.argovisum.domain.models.Algorithm
import com.idianfuture.argovisum.domain.repository.AlgorithmRepository
import com.idianfuture.argovisum.domain.models.VisualStep
import com.idianfuture.argovisum.domain.usecase.GetAlgorithmsUseCase
import com.idianfuture.argovisum.domain.usecase.GetSimulationStepsUseCase
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import dagger.hilt.android.lifecycle.HiltViewModel
import javax.inject.Inject

@HiltViewModel
class AlgorithmViewModel @Inject constructor(
    private val getAlgorithmsUseCase: GetAlgorithmsUseCase,
    private val getSimulationStepsUseCase: GetSimulationStepsUseCase,
    private val repository: AlgorithmRepository
) : ViewModel() {

    private val _algorithms = MutableStateFlow<List<Algorithm>>(emptyList())
    val algorithms: StateFlow<List<Algorithm>> = _algorithms.asStateFlow()

    private val _selectedAlgorithm = MutableStateFlow<Algorithm?>(null)
    val selectedAlgorithm: StateFlow<Algorithm?> = _selectedAlgorithm.asStateFlow()

    private val _simulationSteps = MutableStateFlow<List<VisualStep>>(emptyList())
    val simulationSteps: StateFlow<List<VisualStep>> = _simulationSteps.asStateFlow()

    private val _currentStep = MutableStateFlow(0)
    val currentStep: StateFlow<Int> = _currentStep.asStateFlow()

    private val _isPlaying = MutableStateFlow(false)
    val isPlaying: StateFlow<Boolean> = _isPlaying.asStateFlow()

    private var playbackJob: Job? = null

    init {
        loadAlgorithms()
    }

    fun loadAlgorithms() {
        viewModelScope.launch {
            _algorithms.value = getAlgorithmsUseCase()
        }
    }

    fun selectAlgorithm(algorithmId: String) {
        viewModelScope.launch {
            val algo = repository.getAlgorithmById(algorithmId)
            _selectedAlgorithm.value = algo
            val steps = getSimulationStepsUseCase(algorithmId)
            _simulationSteps.value = steps
            _currentStep.value = 0
            stopPlayback()
        }
    }

    fun nextStep() {
        if (_currentStep.value < _simulationSteps.value.size - 1) {
            _currentStep.value++
        } else {
            stopPlayback()
        }
    }

    fun prevStep() {
        if (_currentStep.value > 0) {
            _currentStep.value--
        }
    }

    fun resetSimulation() {
        _currentStep.value = 0
        stopPlayback()
    }

    fun togglePlayback() {
        if (_isPlaying.value) {
            stopPlayback()
        } else {
            startPlayback()
        }
    }

    private fun startPlayback() {
        _isPlaying.value = true
        playbackJob = viewModelScope.launch {
            while (_isPlaying.value && _currentStep.value < _simulationSteps.value.size - 1) {
                delay(1500)
                nextStep()
            }
            _isPlaying.value = false
        }
    }

    private fun stopPlayback() {
        _isPlaying.value = false
        playbackJob?.cancel()
        playbackJob = null
    }

    override fun onCleared() {
        super.onCleared()
        stopPlayback()
    }
}
