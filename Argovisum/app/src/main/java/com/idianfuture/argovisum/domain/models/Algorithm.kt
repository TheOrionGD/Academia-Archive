package com.idianfuture.argovisum.domain.models

data class Algorithm(
    val id: String,
    val name: String,
    val category: String, // e.g. "Sorting", "Searching", "Graph", "Dynamic Programming"
    val timeComplexityWorst: String,
    val timeComplexityAverage: String,
    val timeComplexityBest: String,
    val spaceComplexity: String,
    val description: String,
    val codeTemplate: String,
    val difficulty: String // "Easy", "Medium", "Hard"
)
