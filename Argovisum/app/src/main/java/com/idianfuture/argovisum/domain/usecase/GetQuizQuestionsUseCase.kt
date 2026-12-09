package com.idianfuture.argovisum.domain.usecase

import com.idianfuture.argovisum.domain.models.Quiz
import com.idianfuture.argovisum.domain.repository.QuizRepository
import javax.inject.Inject

class GetQuizQuestionsUseCase @Inject constructor(private val repository: QuizRepository) {
    suspend operator fun invoke(algorithmId: String): List<Quiz> {
        return repository.getQuestionsForAlgorithm(algorithmId)
    }
}
