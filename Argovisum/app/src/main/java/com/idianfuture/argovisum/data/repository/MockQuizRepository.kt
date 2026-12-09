package com.idianfuture.argovisum.data.repository

import com.idianfuture.argovisum.domain.models.Quiz
import com.idianfuture.argovisum.domain.repository.QuizRepository

class MockQuizRepository : QuizRepository {
    private val quizQuestions = mapOf(
        "quick_sort" to listOf(
            Quiz(
                id = "qs_1",
                algorithmId = "quick_sort",
                question = "What is the average time complexity of the Quick Sort algorithm?",
                options = listOf("O(n log n)", "O(n²)", "O(log n)", "O(n)"),
                correctOptionIndex = 0,
                explanation = "Quick Sort partitions the array recursively. On average, the partition splits the array in half, leading to a recurrence of T(n) = 2T(n/2) + O(n), which solves to O(n log n)."
            ),
            Quiz(
                id = "qs_2",
                algorithmId = "quick_sort",
                question = "Which of the following elements is typically chosen as a pivot in Quick Sort?",
                options = listOf("First element", "Last element", "Random element", "Any of the above"),
                correctOptionIndex = 3,
                explanation = "Any element can be selected as the pivot. Common choices include the first, last, middle (median-of-three), or a randomly selected element."
            ),
            Quiz(
                id = "qs_3",
                algorithmId = "quick_sort",
                question = "What is the worst-case space complexity of Quick Sort due to the call stack?",
                options = listOf("O(1)", "O(log n)", "O(n)", "O(n log n)"),
                correctOptionIndex = 2,
                explanation = "In the worst case (when the array is already sorted and the first or last element is chosen as pivot), the recursion tree depth is O(n), causing O(n) space complexity on the stack."
            )
        ),
        "bubble_sort" to listOf(
            Quiz(
                id = "bs_1",
                algorithmId = "bubble_sort",
                question = "What is the worst-case time complexity of Bubble Sort?",
                options = listOf("O(n log n)", "O(n²)", "O(n)", "O(1)"),
                correctOptionIndex = 1,
                explanation = "Bubble Sort compares each pair of adjacent items and swaps them if they are in the wrong order. This requires nested loops, leading to O(n²) in the worst case."
            ),
            Quiz(
                id = "bs_2",
                algorithmId = "bubble_sort",
                question = "What is the best-case time complexity of Bubble Sort (when optimized with a swapped flag)?",
                options = listOf("O(n log n)", "O(n²)", "O(n)", "O(1)"),
                correctOptionIndex = 2,
                explanation = "If the array is already sorted, an optimized Bubble Sort makes one pass without any swaps, terminating early in O(n) time."
            )
        ),
        "binary_search" to listOf(
            Quiz(
                id = "bin_1",
                algorithmId = "binary_search",
                question = "Which condition must be met before performing Binary Search?",
                options = listOf("Array must be unsorted", "Array must be sorted", "Array size must be even", "Array must contain only positive integers"),
                correctOptionIndex = 1,
                explanation = "Binary Search relies on sorted elements to make partition decisions (left vs. right). Otherwise, it cannot determine which half to discard."
            ),
            Quiz(
                id = "bin_2",
                algorithmId = "binary_search",
                question = "What is the time complexity of Binary Search?",
                options = listOf("O(n)", "O(n log n)", "O(log n)", "O(1)"),
                correctOptionIndex = 2,
                explanation = "Each step of Binary Search cuts the search space in half, resulting in a logarithmic recurrence of O(log n)."
            )
        ),
        "dijkstra" to listOf(
            Quiz(
                id = "dj_1",
                algorithmId = "dijkstra",
                question = "Dijkstra's Algorithm fails or is incorrect in the presence of what?",
                options = listOf("Unweighted edges", "Directed edges", "Negative edge weights", "Disconnected components"),
                correctOptionIndex = 2,
                explanation = "Dijkstra assumes that adding an edge to a path can never decrease its total length. Negative weights violate this assumption."
            )
        )
    )

    override suspend fun getQuestionsForAlgorithm(algorithmId: String): List<Quiz> {
        return quizQuestions[algorithmId] ?: quizQuestions["quick_sort"]!!
    }

    override suspend fun submitQuizResult(
        algorithmId: String,
        score: Int,
        totalQuestions: Int
    ): Result<Unit> {
        return Result.success(Unit)
    }
}
