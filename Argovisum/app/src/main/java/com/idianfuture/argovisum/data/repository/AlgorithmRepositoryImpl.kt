package com.idianfuture.argovisum.data.repository

import com.idianfuture.argovisum.data.remote.api.AlgorithmApiService
import com.idianfuture.argovisum.domain.models.Algorithm
import com.idianfuture.argovisum.domain.models.VisualStep
import com.idianfuture.argovisum.domain.repository.AlgorithmRepository
import javax.inject.Inject

class AlgorithmRepositoryImpl @Inject constructor(
    private val algorithmApiService: AlgorithmApiService
) : AlgorithmRepository {

    override suspend fun getAlgorithms(): List<Algorithm> {
        return try {
            val dtoList = algorithmApiService.getAlgorithms()
            dtoList.map { dto ->
                val mockAlgo = MockAlgorithmRepository().getAlgorithms().find { it.id == dto.id }
                Algorithm(
                    id = dto.id,
                    name = dto.name,
                    category = dto.category,
                    timeComplexityWorst = dto.timeComplexity.worst,
                    timeComplexityAverage = dto.timeComplexity.average,
                    timeComplexityBest = dto.timeComplexity.best,
                    spaceComplexity = dto.spaceComplexity,
                    description = dto.description,
                    codeTemplate = mockAlgo?.codeTemplate ?: "",
                    difficulty = dto.difficulty ?: mockAlgo?.difficulty ?: "Easy"
                )
            }
        } catch (e: Exception) {
            // Fallback to local mock if server is down (during dev)
            MockAlgorithmRepository().getAlgorithms()
        }
    }

    override suspend fun getAlgorithmById(id: String): Algorithm? {
        return try {
            val dto = algorithmApiService.getAlgorithmById(id)
            val mockAlgo = MockAlgorithmRepository().getAlgorithms().find { it.id == dto.id }
            Algorithm(
                id = dto.id,
                name = dto.name,
                category = dto.category,
                timeComplexityWorst = dto.timeComplexity.worst,
                timeComplexityAverage = dto.timeComplexity.average,
                timeComplexityBest = dto.timeComplexity.best,
                spaceComplexity = dto.spaceComplexity,
                description = dto.description,
                codeTemplate = mockAlgo?.codeTemplate ?: "",
                difficulty = dto.difficulty ?: mockAlgo?.difficulty ?: "Easy"
            )
        } catch (e: Exception) {
            MockAlgorithmRepository().getAlgorithmById(id)
        }
    }

    override suspend fun getSimulationSteps(id: String): List<VisualStep> {
        // We use the local AlgorithmEngine to generate steps for now
        // A server could return these instead, but generating locally is more robust and avoids latency.
        return AlgorithmEngine.generateSteps(id)
    }
}
