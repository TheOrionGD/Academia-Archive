package com.idianfuture.argovisum.data.remote.dto

import com.google.gson.annotations.SerializedName

data class AlgorithmDto(
    @SerializedName("_id") val id: String,
    val name: String,
    val description: String,
    val category: String,
    val timeComplexity: ComplexityDto,
    val spaceComplexity: String,
    val useCases: List<String>,
    val difficulty: String?
)

data class ComplexityDto(
    val best: String,
    val average: String,
    val worst: String
)
