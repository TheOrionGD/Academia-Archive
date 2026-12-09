package com.idianfuture.argovisum.data.remote.api

import com.idianfuture.argovisum.data.remote.dto.AlgorithmDto
import retrofit2.http.GET
import retrofit2.http.Path

interface AlgorithmApiService {
    @GET("api/algorithms")
    suspend fun getAlgorithms(): List<AlgorithmDto>

    @GET("api/algorithms/{id}")
    suspend fun getAlgorithmById(@Path("id") id: String): AlgorithmDto
}
