package com.idianfuture.argovisum.data.repository

import com.idianfuture.argovisum.domain.models.VisualStep

object AlgorithmEngine {

    fun generateSteps(algorithmId: String, customInput: List<Int>? = null): List<VisualStep> {
        return when (algorithmId) {
            "bubble_sort" -> runBubbleSort(customInput ?: listOf(18, 5, 12, 9, 14, 7))
            "selection_sort" -> runSelectionSort(customInput ?: listOf(14, 18, 5, 12, 9))
            "quick_sort" -> runQuickSort(customInput ?: listOf(15, 8, 20, 12, 5, 17, 10))
            "merge_sort" -> runMergeSort(customInput ?: listOf(18, 10, 8, 15, 6, 20))
            "binary_search" -> runBinarySearch(customInput ?: listOf(3, 5, 8, 12, 15, 17, 20), 15)
            "linear_search" -> runLinearSearch(customInput ?: listOf(15, 8, 20, 12, 5, 17), 12)
            "dijkstra" -> runDijkstra(customInput ?: listOf(0, 99, 99, 99, 99))
            "bfs" -> runBFS()
            "dfs" -> runDFS()
            "knapsack" -> runKnapsack()
            "fibonacci" -> runFibonacci(customInput?.size ?: 6)
            else -> runBubbleSort(customInput ?: listOf(18, 5, 12, 9, 14, 7))
        }
    }

    private fun runBubbleSort(input: List<Int>): List<VisualStep> {
        val steps = mutableListOf<VisualStep>()
        val arr = input.toMutableList()
        steps.add(VisualStep(arr.toList(), -1, -1, -1, "Initial unsorted array: ${arr}"))
        
        val n = arr.size
        for (i in 0 until n - 1) {
            var swapped = false
            for (j in 0 until n - i - 1) {
                steps.add(VisualStep(arr.toList(), -1, j, j + 1, "Comparing elements at index $j (${arr[j]}) and ${j+1} (${arr[j+1]})"))
                if (arr[j] > arr[j + 1]) {
                    val temp = arr[j]
                    arr[j] = arr[j + 1]
                    arr[j + 1] = temp
                    swapped = true
                    steps.add(VisualStep(arr.toList(), -1, j, j + 1, "Swapped ${arr[j+1]} and ${arr[j]} since ${arr[j+1]} > ${arr[j]}"))
                }
            }
            if (!swapped) {
                steps.add(VisualStep(arr.toList(), -1, -1, -1, "No swaps in this pass. Array is sorted!"))
                break
            }
        }
        steps.add(VisualStep(arr.toList(), -1, -1, -1, "Bubble Sort completed. Sorted array: ${arr}"))
        return steps
    }

    private fun runSelectionSort(input: List<Int>): List<VisualStep> {
        val steps = mutableListOf<VisualStep>()
        val arr = input.toMutableList()
        steps.add(VisualStep(arr.toList(), -1, -1, -1, "Initial unsorted array: ${arr}"))
        
        val n = arr.size
        for (i in 0 until n) {
            var minIdx = i
            steps.add(VisualStep(arr.toList(), minIdx, i, -1, "Assume minimum element is at index $i (${arr[i]})"))
            for (j in i + 1 until n) {
                steps.add(VisualStep(arr.toList(), minIdx, i, j, "Comparing current minimum (${arr[minIdx]}) with element at index $j (${arr[j]})"))
                if (arr[j] < arr[minIdx]) {
                    minIdx = j
                    steps.add(VisualStep(arr.toList(), minIdx, i, j, "New minimum found at index $minIdx (${arr[minIdx]})"))
                }
            }
            if (minIdx != i) {
                val temp = arr[i]
                arr[i] = arr[minIdx]
                arr[minIdx] = temp
                steps.add(VisualStep(arr.toList(), minIdx, i, -1, "Swapped element at index $i with minimum at index $minIdx"))
            }
        }
        steps.add(VisualStep(arr.toList(), -1, -1, -1, "Selection Sort completed. Sorted array: ${arr}"))
        return steps
    }

    private fun runQuickSort(input: List<Int>): List<VisualStep> {
        val steps = mutableListOf<VisualStep>()
        val arr = input.toMutableList()
        steps.add(VisualStep(arr.toList(), -1, -1, -1, "Initial unsorted array: ${arr}"))
        
        fun quickSortHelper(low: Int, high: Int) {
            if (low < high) {
                val pivot = arr[high]
                steps.add(VisualStep(arr.toList(), high, -1, -1, "Picked pivot value $pivot at index $high for partition range [$low, $high]"))
                var i = low - 1
                for (j in low until high) {
                    steps.add(VisualStep(arr.toList(), high, i.coerceAtLeast(0), j, "Comparing arr[$j] (${arr[j]}) with pivot $pivot"))
                    if (arr[j] < pivot) {
                        i++
                        val temp = arr[i]
                        arr[i] = arr[j]
                        arr[j] = temp
                        steps.add(VisualStep(arr.toList(), high, i, j, "Swapped arr[$j] (${arr[j]}) with arr[$i] (${arr[i]}) since it is smaller than pivot"))
                    }
                }
                val temp = arr[i + 1]
                arr[i + 1] = arr[high]
                arr[high] = temp
                val pi = i + 1
                steps.add(VisualStep(arr.toList(), pi, -1, -1, "Placed pivot $pivot in its correct position at index $pi"))
                
                quickSortHelper(low, pi - 1)
                quickSortHelper(pi + 1, high)
            }
        }
        
        quickSortHelper(0, arr.size - 1)
        steps.add(VisualStep(arr.toList(), -1, -1, -1, "Quick Sort completed. Sorted array: ${arr}"))
        return steps
    }

    private fun runMergeSort(input: List<Int>): List<VisualStep> {
        val steps = mutableListOf<VisualStep>()
        val arr = input.toMutableList()
        steps.add(VisualStep(arr.toList(), -1, -1, -1, "Initial unsorted array: ${arr}"))
        
        fun merge(l: Int, m: Int, r: Int) {
            val leftList = arr.subList(l, m + 1).toList()
            val rightList = arr.subList(m + 1, r + 1).toList()
            
            var i = 0
            var j = 0
            var k = l
            
            steps.add(VisualStep(arr.toList(), -1, l, r, "Merging segments [$l, $m] and [${m + 1}, $r]"))
            
            while (i < leftList.size && j < rightList.size) {
                if (leftList[i] <= rightList[j]) {
                    arr[k] = leftList[i]
                    i++
                } else {
                    arr[k] = rightList[j]
                    j++
                }
                steps.add(VisualStep(arr.toList(), -1, k, -1, "Placed element ${arr[k]} at index $k during merge"))
                k++
            }
            
            while (i < leftList.size) {
                arr[k] = leftList[i]
                steps.add(VisualStep(arr.toList(), -1, k, -1, "Copying remaining left element ${arr[k]} to index $k"))
                i++
                k++
            }
            
            while (j < rightList.size) {
                arr[k] = rightList[j]
                steps.add(VisualStep(arr.toList(), -1, k, -1, "Copying remaining right element ${arr[k]} to index $k"))
                j++
                k++
            }
        }
        
        fun mergeSortHelper(l: Int, r: Int) {
            if (l < r) {
                val m = l + (r - l) / 2
                steps.add(VisualStep(arr.toList(), -1, l, r, "Splitting range [$l, $r] at midpoint $m"))
                mergeSortHelper(l, m)
                mergeSortHelper(m + 1, r)
                merge(l, m, r)
            }
        }
        
        mergeSortHelper(0, arr.size - 1)
        steps.add(VisualStep(arr.toList(), -1, -1, -1, "Merge Sort completed. Sorted array: ${arr}"))
        return steps
    }

    private fun runBinarySearch(input: List<Int>, target: Int): List<VisualStep> {
        val steps = mutableListOf<VisualStep>()
        val arr = input.sorted()
        steps.add(VisualStep(arr.toList(), -1, -1, -1, "Target is $target. Initial sorted search array: ${arr}"))
        
        var low = 0
        var high = arr.size - 1
        while (low <= high) {
            val mid = (low + high) / 2
            steps.add(VisualStep(arr.toList(), mid, low, high, "Low pointer: $low, High pointer: $high. Calculated mid index: $mid (${arr[mid]})"))
            if (arr[mid] == target) {
                steps.add(VisualStep(arr.toList(), mid, low, high, "Found target $target at mid index $mid!"))
                return steps
            }
            if (arr[mid] < target) {
                low = mid + 1
                steps.add(VisualStep(arr.toList(), mid, low, high, "Since ${arr[mid]} < $target, search right half."))
            } else {
                high = mid - 1
                steps.add(VisualStep(arr.toList(), mid, low, high, "Since ${arr[mid]} > $target, search left half."))
            }
        }
        steps.add(VisualStep(arr.toList(), -1, -1, -1, "Target $target not found in the array."))
        return steps
    }

    private fun runLinearSearch(input: List<Int>, target: Int): List<VisualStep> {
        val steps = mutableListOf<VisualStep>()
        val arr = input.toList()
        steps.add(VisualStep(arr.toList(), -1, -1, -1, "Searching for $target in array sequentially."))
        
        for (i in arr.indices) {
            steps.add(VisualStep(arr.toList(), -1, i, -1, "Checking index $i: value ${arr[i]} vs target $target"))
            if (arr[i] == target) {
                steps.add(VisualStep(arr.toList(), i, i, -1, "Found target $target at index $i!"))
                return steps
            }
        }
        steps.add(VisualStep(arr.toList(), -1, -1, -1, "Target $target not found."))
        return steps
    }

    private fun runDijkstra(input: List<Int>): List<VisualStep> {
        val steps = mutableListOf<VisualStep>()
        val dist = input.toMutableList()
        val visited = BooleanArray(dist.size)
        steps.add(VisualStep(dist.toList(), -1, -1, -1, "Dijkstra: initial path distance array: ${dist}"))
        
        dist[0] = 0
        for (i in dist.indices) {
            var minVal = 999
            var minIdx = -1
            for (j in dist.indices) {
                if (!visited[j] && dist[j] < minVal) {
                    minVal = dist[j]
                    minIdx = j
                }
            }
            if (minIdx == -1) break
            visited[minIdx] = true
            steps.add(VisualStep(dist.toList(), minIdx, -1, -1, "Selected vertex $minIdx with minimum distance $minVal. Visited set updated."))
            
            for (v in dist.indices) {
                if (!visited[v]) {
                    val weight = when {
                        minIdx == 0 && v == 1 -> 4
                        minIdx == 0 && v == 2 -> 8
                        minIdx == 1 && v == 2 -> 3
                        minIdx == 2 && v == 3 -> 4
                        minIdx == 3 && v == 4 -> 4
                        else -> 0
                    }
                    if (weight > 0 && dist[minIdx] + weight < dist[v]) {
                        dist[v] = dist[minIdx] + weight
                        steps.add(VisualStep(dist.toList(), minIdx, v, -1, "Relaxed edge $minIdx -> $v: updated distance to $v to ${dist[v]}"))
                    }
                }
            }
        }
        steps.add(VisualStep(dist.toList(), -1, -1, -1, "Dijkstra completed. Shortest path distances: ${dist}"))
        return steps
    }

    private fun runBFS(): List<VisualStep> {
        val steps = mutableListOf<VisualStep>()
        val visited = mutableListOf(0, 0, 0, 0, 0)
        val queue = ArrayDeque<Int>()
        
        queue.add(0)
        visited[0] = 1
        steps.add(VisualStep(visited.toList(), 0, -1, -1, "Enqueued source vertex 0. Visited status: ${visited}"))
        
        val adjList = mapOf(
            0 to listOf(1, 2),
            1 to listOf(0, 3),
            2 to listOf(0, 4),
            3 to listOf(1),
            4 to listOf(2)
        )
        
        while (queue.isNotEmpty()) {
            val u = queue.removeFirst()
            steps.add(VisualStep(visited.toList(), u, -1, -1, "Dequeued node $u. Processing its neighbors..."))
            for (v in adjList[u] ?: emptyList()) {
                if (visited[v] == 0) {
                    visited[v] = 1
                    queue.add(v)
                    steps.add(VisualStep(visited.toList(), u, v, -1, "Neighbor $v is unvisited. Marked visited and enqueued."))
                }
            }
        }
        steps.add(VisualStep(visited.toList(), -1, -1, -1, "BFS traversal finished. Queue is empty."))
        return steps
    }

    private fun runDFS(): List<VisualStep> {
        val steps = mutableListOf<VisualStep>()
        val visited = mutableListOf(0, 0, 0, 0, 0)
        
        val adjList = mapOf(
            0 to listOf(1, 2),
            1 to listOf(3),
            2 to listOf(4),
            3 to emptyList(),
            4 to emptyList()
        )
        
        fun dfsHelper(u: Int) {
            visited[u] = 1
            steps.add(VisualStep(visited.toList(), u, -1, -1, "Visited node $u. Visited status: ${visited}"))
            for (v in adjList[u] ?: emptyList()) {
                if (visited[v] == 0) {
                    steps.add(VisualStep(visited.toList(), u, v, -1, "Traversing edge $u -> $v recursively."))
                    dfsHelper(v)
                }
            }
        }
        
        dfsHelper(0)
        steps.add(VisualStep(visited.toList(), -1, -1, -1, "DFS traversal completed."))
        return steps
    }

    private fun runKnapsack(): List<VisualStep> {
        val steps = mutableListOf<VisualStep>()
        val weights = listOf(1, 2, 3)
        val values = listOf(10, 15, 40)
        val capacity = 5
        val dpRow = mutableListOf(0, 0, 0, 0, 0, 0)
        steps.add(VisualStep(dpRow.toList(), -1, -1, -1, "Knapsack: weights=${weights}, values=${values}. Initial DP values: ${dpRow}"))
        
        for (i in weights.indices) {
            val w = weights[i]
            val v = values[i]
            for (cap in capacity downTo w) {
                val prev = dpRow[cap]
                val inclusion = dpRow[cap - w] + v
                if (inclusion > prev) {
                    dpRow[cap] = inclusion
                    steps.add(VisualStep(dpRow.toList(), i, cap, cap - w, "Item $i (wt=$w, val=$v): DP[$cap] updated to max(prev=$prev, inclusion=$inclusion) = $inclusion"))
                }
            }
        }
        steps.add(VisualStep(dpRow.toList(), -1, -1, -1, "Knapsack completed. Maximum value: ${dpRow[capacity]}"))
        return steps
    }

    private fun runFibonacci(n: Int): List<VisualStep> {
        val steps = mutableListOf<VisualStep>()
        val fibTable = MutableList(n + 1) { 0 }
        
        fibTable[0] = 0
        steps.add(VisualStep(fibTable.toList(), 0, -1, -1, "Base Case: F[0] = 0"))
        
        if (n >= 1) {
            fibTable[1] = 1
            steps.add(VisualStep(fibTable.toList(), 1, -1, -1, "Base Case: F[1] = 1"))
        }
        
        for (i in 2..n) {
            fibTable[i] = fibTable[i - 1] + fibTable[i - 2]
            steps.add(VisualStep(fibTable.toList(), i, i - 1, i - 2, "Compute F[$i] = F[${i-1}] (${fibTable[i-1]}) + F[${i-2}] (${fibTable[i-2]}) = ${fibTable[i]}"))
        }
        steps.add(VisualStep(fibTable.toList(), -1, -1, -1, "Fibonacci calculation complete for n=$n."))
        return steps
    }
}
