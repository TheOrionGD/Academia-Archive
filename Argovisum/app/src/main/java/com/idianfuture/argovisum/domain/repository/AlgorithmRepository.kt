package com.idianfuture.argovisum.domain.repository

import com.idianfuture.argovisum.domain.models.Algorithm
import com.idianfuture.argovisum.domain.models.VisualStep

interface AlgorithmRepository {
    suspend fun getAlgorithms(): List<Algorithm>
    suspend fun getAlgorithmById(id: String): Algorithm?
    suspend fun getSimulationSteps(id: String): List<VisualStep>
}
