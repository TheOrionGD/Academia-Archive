package com.idianfuture.argovisum.data.remote.api

import com.idianfuture.argovisum.data.remote.dto.QuizDto
import com.idianfuture.argovisum.data.remote.dto.SubmitQuizRequest
import com.idianfuture.argovisum.data.remote.dto.SubmitQuizResponse
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.POST
import retrofit2.http.Path

interface QuizApiService {
    @GET("api/quizzes/{algorithmId}")
    suspend fun getQuestionsForAlgorithm(@Path("algorithmId") algorithmId: String): List<QuizDto>

    @POST("api/quizzes/submit")
    suspend fun submitQuizResult(@Body request: SubmitQuizRequest): SubmitQuizResponse
}
