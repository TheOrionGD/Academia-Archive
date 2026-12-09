package com.idianfuture.argovisum.domain.models

data class Quiz(
    val id: String,
    val algorithmId: String,
    val question: String,
    val options: List<String>,
    val correctOptionIndex: Int,
    val explanation: String
)
