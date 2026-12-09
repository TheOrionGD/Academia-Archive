package com.idianfuture.argovisum.domain.usecase

import com.idianfuture.argovisum.domain.models.VisualStep
import com.idianfuture.argovisum.domain.repository.AlgorithmRepository
import javax.inject.Inject

class GetSimulationStepsUseCase @Inject constructor(private val repository: AlgorithmRepository) {
    suspend operator fun invoke(algorithmId: String): List<VisualStep> {
        return repository.getSimulationSteps(algorithmId)
    }
}
