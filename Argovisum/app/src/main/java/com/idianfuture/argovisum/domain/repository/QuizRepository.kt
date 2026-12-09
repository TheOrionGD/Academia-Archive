package com.idianfuture.argovisum.domain.repository

import com.idianfuture.argovisum.domain.models.Quiz

interface QuizRepository {
    suspend fun getQuestionsForAlgorithm(algorithmId: String): List<Quiz>
    suspend fun submitQuizResult(algorithmId: String, score: Int, totalQuestions: Int): Result<Unit>
}
