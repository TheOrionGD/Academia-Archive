package com.idianfuture.argovisum.domain.models

data class VisualStep(
    val array: List<Int>,
    val pivotIdx: Int,
    val activeL: Int,
    val activeR: Int,
    val stateMsg: String
)
