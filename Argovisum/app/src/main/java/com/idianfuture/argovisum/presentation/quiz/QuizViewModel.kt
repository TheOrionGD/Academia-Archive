package com.idianfuture.argovisum.presentation.quiz

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.idianfuture.argovisum.domain.models.Quiz
import com.idianfuture.argovisum.domain.repository.QuizRepository
import com.idianfuture.argovisum.domain.usecase.GetQuizQuestionsUseCase
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class QuizViewModel @Inject constructor(
    private val getQuizQuestionsUseCase: GetQuizQuestionsUseCase,
    private val quizRepository: QuizRepository
) : ViewModel() {

    private val _questions = MutableStateFlow<List<Quiz>>(emptyList())
    val questions: StateFlow<List<Quiz>> = _questions.asStateFlow()

    private val _currentQuestionIndex = MutableStateFlow(0)
    val currentQuestionIndex: StateFlow<Int> = _currentQuestionIndex.asStateFlow()

    private val _selectedAnswerIndex = MutableStateFlow<Int?>(null)
    val selectedAnswerIndex: StateFlow<Int?> = _selectedAnswerIndex.asStateFlow()

    private val _isSubmitted = MutableStateFlow(false)
    val isSubmitted: StateFlow<Boolean> = _isSubmitted.asStateFlow()

    private val _correctAnswersCount = MutableStateFlow(0)
    val correctAnswersCount: StateFlow<Int> = _correctAnswersCount.asStateFlow()

    private val _isQuizFinished = MutableStateFlow(false)
    val isQuizFinished: StateFlow<Boolean> = _isQuizFinished.asStateFlow()

    fun loadQuestions(algorithmId: String) {
        viewModelScope.launch {
            _questions.value = getQuizQuestionsUseCase(algorithmId)
            _currentQuestionIndex.value = 0
            _selectedAnswerIndex.value = null
            _isSubmitted.value = false
            _correctAnswersCount.value = 0
            _isQuizFinished.value = false
        }
    }

    fun selectAnswer(index: Int) {
        if (!_isSubmitted.value) {
            _selectedAnswerIndex.value = index
        }
    }

    fun submitAnswer() {
        if (_selectedAnswerIndex.value != null && !_isSubmitted.value) {
            _isSubmitted.value = true
            val currentQuestion = _questions.value.getOrNull(_currentQuestionIndex.value)
            if (currentQuestion != null && _selectedAnswerIndex.value == currentQuestion.correctOptionIndex) {
                _correctAnswersCount.value++
            }
        }
    }

    fun nextQuestion() {
        if (_currentQuestionIndex.value < _questions.value.size - 1) {
            _currentQuestionIndex.value++
            _selectedAnswerIndex.value = null
            _isSubmitted.value = false
        } else {
            _isQuizFinished.value = true
        }
    }
}
