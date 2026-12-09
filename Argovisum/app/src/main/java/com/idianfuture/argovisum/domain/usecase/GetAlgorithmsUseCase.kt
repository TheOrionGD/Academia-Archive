package com.idianfuture.argovisum.domain.usecase

import com.idianfuture.argovisum.domain.models.Algorithm
import com.idianfuture.argovisum.domain.repository.AlgorithmRepository
import javax.inject.Inject

class GetAlgorithmsUseCase @Inject constructor(private val repository: AlgorithmRepository) {
    suspend operator fun invoke(): List<Algorithm> {
        return repository.getAlgorithms()
    }
}
