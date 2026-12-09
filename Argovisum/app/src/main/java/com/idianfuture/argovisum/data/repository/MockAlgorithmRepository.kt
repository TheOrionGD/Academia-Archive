package com.idianfuture.argovisum.data.repository

import com.idianfuture.argovisum.domain.models.Algorithm
import com.idianfuture.argovisum.domain.models.VisualStep
import com.idianfuture.argovisum.domain.repository.AlgorithmRepository

class MockAlgorithmRepository : AlgorithmRepository {

    private val algorithms = listOf(
        Algorithm(
            id = "quick_sort",
            name = "Quick Sort",
            category = "Sorting",
            timeComplexityWorst = "O(n²)",
            timeComplexityAverage = "O(n log n)",
            timeComplexityBest = "O(n log n)",
            spaceComplexity = "O(log n)",
            description = "Quick Sort is a highly efficient divide-and-conquer sorting algorithm that partitions an array into sub-arrays around a chosen pivot element, recursively sorting them.",
            codeTemplate = """
                fun quickSort(arr: IntArray, low: Int, high: Int) {
                    if (low < high) {
                        val p = partition(arr, low, high)
                        quickSort(arr, low, p - 1)
                        quickSort(arr, p + 1, high)
                    }
                }
            """.trimIndent(),
            difficulty = "Medium"
        ),
        Algorithm(
            id = "merge_sort",
            name = "Merge Sort",
            category = "Sorting",
            timeComplexityWorst = "O(n log n)",
            timeComplexityAverage = "O(n log n)",
            timeComplexityBest = "O(n log n)",
            spaceComplexity = "O(n)",
            description = "Merge Sort is a classic divide-and-conquer algorithm. It divides the input array into two halves, calls itself for the two halves, and then merges the two sorted halves.",
            codeTemplate = """
                fun mergeSort(arr: IntArray, l: Int, r: Int) {
                    if (l < r) {
                        val m = l + (r - l) / 2
                        mergeSort(arr, l, m)
                        mergeSort(arr, m + 1, r)
                        merge(arr, l, m, r)
                    }
                }
            """.trimIndent(),
            difficulty = "Medium"
        ),
        Algorithm(
            id = "bubble_sort",
            name = "Bubble Sort",
            category = "Sorting",
            timeComplexityWorst = "O(n²)",
            timeComplexityAverage = "O(n²)",
            timeComplexityBest = "O(n)",
            spaceComplexity = "O(1)",
            description = "Bubble Sort repeatedly steps through the list, compares adjacent elements and swaps them if they are in the wrong order.",
            codeTemplate = """
                fun bubbleSort(arr: IntArray) {
                    for (i in 0 until arr.size - 1) {
                        for (j in 0 until arr.size - i - 1) {
                            if (arr[j] > arr[j+1]) {
                                val temp = arr[j]
                                arr[j] = arr[j+1]
                                arr[j+1] = temp
                            }
                        }
                    }
                }
            """.trimIndent(),
            difficulty = "Easy"
        ),
        Algorithm(
            id = "selection_sort",
            name = "Selection Sort",
            category = "Sorting",
            timeComplexityWorst = "O(n²)",
            timeComplexityAverage = "O(n²)",
            timeComplexityBest = "O(n²)",
            spaceComplexity = "O(1)",
            description = "Selection Sort divides the array into sorted and unsorted parts. It repeatedly finds the minimum element from the unsorted part and puts it at the beginning.",
            codeTemplate = """
                fun selectionSort(arr: IntArray) {
                    for (i in arr.indices) {
                        var minIdx = i
                        for (j in i + 1 until arr.size) {
                            if (arr[j] < arr[minIdx]) minIdx = j
                        }
                        val temp = arr[minIdx]
                        arr[minIdx] = arr[i]
                        arr[i] = temp
                    }
                }
            """.trimIndent(),
            difficulty = "Easy"
        ),
        Algorithm(
            id = "binary_search",
            name = "Binary Search",
            category = "Searching",
            timeComplexityWorst = "O(log n)",
            timeComplexityAverage = "O(log n)",
            timeComplexityBest = "O(1)",
            spaceComplexity = "O(1)",
            description = "Binary Search searches a sorted array by repeatedly dividing the search interval in half, eliminating the half that cannot contain the target.",
            codeTemplate = """
                fun binarySearch(arr: IntArray, target: Int): Int {
                    var low = 0
                    var high = arr.size - 1
                    while (low <= high) {
                        val mid = (low + high) / 2
                        if (arr[mid] == target) return mid
                        if (arr[mid] < target) low = mid + 1
                        else high = mid - 1
                    }
                    return -1
                }
            """.trimIndent(),
            difficulty = "Easy"
        ),
        Algorithm(
            id = "linear_search",
            name = "Linear Search",
            category = "Searching",
            timeComplexityWorst = "O(n)",
            timeComplexityAverage = "O(n)",
            timeComplexityBest = "O(1)",
            spaceComplexity = "O(1)",
            description = "Linear Search checks every element of the list sequentially until a match is found or the whole list has been searched.",
            codeTemplate = """
                fun linearSearch(arr: IntArray, target: Int): Int {
                    for (i in arr.indices) {
                        if (arr[i] == target) return i
                    }
                    return -1
                }
            """.trimIndent(),
            difficulty = "Easy"
        ),
        Algorithm(
            id = "dijkstra",
            name = "Dijkstra's Algorithm",
            category = "Graph",
            timeComplexityWorst = "O(V²)",
            timeComplexityAverage = "O(E log V)",
            timeComplexityBest = "O(E log V)",
            spaceComplexity = "O(V)",
            description = "Dijkstra's Algorithm finds the shortest paths from a single source node to all other nodes in a weighted, non-negatively valued graph.",
            codeTemplate = """
                fun dijkstra(graph: Array<IntArray>, src: Int): IntArray {
                    val dist = IntArray(graph.size) { Int.MAX_VALUE }
                    val visited = BooleanArray(graph.size)
                    dist[src] = 0
                    for (i in graph.indices) {
                        val u = minDistance(dist, visited)
                        visited[u] = true
                        for (v in graph.indices) {
                            if (!visited[v] && graph[u][v] != 0 && dist[u] != Int.MAX_VALUE && dist[u] + graph[u][v] < dist[v]) {
                                dist[v] = dist[u] + graph[u][v]
                            }
                        }
                    }
                    return dist
                }
            """.trimIndent(),
            difficulty = "Hard"
        ),
        Algorithm(
            id = "bfs",
            name = "Breadth-First Search (BFS)",
            category = "Graph",
            timeComplexityWorst = "O(V + E)",
            timeComplexityAverage = "O(V + E)",
            timeComplexityBest = "O(V + E)",
            spaceComplexity = "O(V)",
            description = "BFS traverses a graph layer by layer, visiting all neighbors of a node before moving to their neighbors, using a queue.",
            codeTemplate = """
                fun bfs(startNode: Int, adjList: Map<Int, List<Int>>) {
                    val visited = mutableSetOf<Int>()
                    val queue = ArrayDeque<Int>()
                    visited.add(startNode)
                    queue.add(startNode)
                    while (queue.isNotEmpty()) {
                        val node = queue.removeFirst()
                        for (neighbor in adjList[node] ?: emptyList()) {
                            if (neighbor !in visited) {
                                visited.add(neighbor)
                                queue.add(neighbor)
                            }
                        }
                    }
                }
            """.trimIndent(),
            difficulty = "Medium"
        ),
        Algorithm(
            id = "dfs",
            name = "Depth-First Search (DFS)",
            category = "Graph",
            timeComplexityWorst = "O(V + E)",
            timeComplexityAverage = "O(V + E)",
            timeComplexityBest = "O(V + E)",
            spaceComplexity = "O(V)",
            description = "DFS traverses a graph by exploring as deep as possible along each branch before backtracking, using recursion or a stack.",
            codeTemplate = """
                fun dfs(node: Int, adjList: Map<Int, List<Int>>, visited: MutableSet<Int>) {
                    visited.add(node)
                    for (neighbor in adjList[node] ?: emptyList()) {
                        if (neighbor !in visited) {
                            dfs(neighbor, adjList, visited)
                        }
                    }
                }
            """.trimIndent(),
            difficulty = "Medium"
        ),
        Algorithm(
            id = "knapsack",
            name = "0/1 Knapsack Problem",
            category = "Dynamic Programming",
            timeComplexityWorst = "O(nW)",
            timeComplexityAverage = "O(nW)",
            timeComplexityBest = "O(nW)",
            spaceComplexity = "O(nW)",
            description = "The Knapsack Problem solves how to choose items with given weights and values to maximize the total value in a knapsack of capacity W.",
            codeTemplate = """
                fun knapsack(W: Int, wt: IntArray, valArray: IntArray, n: Int): Int {
                    val dp = Array(n + 1) { IntArray(W + 1) }
                    for (i in 0..n) {
                        for (w in 0..W) {
                            if (i == 0 || w == 0) dp[i][w] = 0
                            else if (wt[i - 1] <= w) {
                                dp[i][w] = maxOf(valArray[i - 1] + dp[i - 1][w - wt[i - 1]], dp[i - 1][w])
                            } else {
                                dp[i][w] = dp[i - 1][w]
                            }
                        }
                    }
                    return dp[n][W]
                }
            """.trimIndent(),
            difficulty = "Hard"
        ),
        Algorithm(
            id = "fibonacci",
            name = "Fibonacci Sequence",
            category = "Dynamic Programming",
            timeComplexityWorst = "O(n)",
            timeComplexityAverage = "O(n)",
            timeComplexityBest = "O(1)",
            spaceComplexity = "O(n)",
            description = "Calculates the nth Fibonacci number efficiently using bottom-up tabulating/memoizing dynamic programming to avoid redundant recursive calls.",
            codeTemplate = """
                fun fib(n: Int): Int {
                    if (n <= 1) return n
                    val f = IntArray(n + 1)
                    f[0] = 0
                    f[1] = 1
                    for (i in 2..n) {
                        f[i] = f[i - 1] + f[i - 2]
                    }
                    return f[n]
                }
            """.trimIndent(),
            difficulty = "Easy"
        )
    )

    override suspend fun getAlgorithms(): List<Algorithm> {
        return algorithms
    }

    override suspend fun getAlgorithmById(id: String): Algorithm? {
        return algorithms.find { it.id == id }
    }

    override suspend fun getSimulationSteps(id: String): List<VisualStep> {
        return AlgorithmEngine.generateSteps(id)
    }
}
