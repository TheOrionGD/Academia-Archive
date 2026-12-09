require('dotenv').config({ path: './Android' });
const mongoose = require('mongoose');
const Algorithm = require('./models/Algorithm');
const Quiz = require('./models/Quiz');
const Badge = require('./models/Badge');

const algorithms = [
  {
    name: 'Bubble Sort',
    description: 'A simple comparison sorting algorithm that repeatedly steps through the list, compares adjacent elements and swaps them if they are in the wrong order.',
    category: 'Sorting',
    timeComplexity: { best: 'O(n)', average: 'O(n²)', worst: 'O(n²)' },
    spaceComplexity: 'O(1)',
    useCases: ['Small datasets', 'Nearly sorted data', 'Educational purposes'],
    difficulty: 'Beginner'
  },
  {
    name: 'Quick Sort',
    description: 'A highly efficient divide-and-conquer sorting algorithm that partitions arrays around a pivot element.',
    category: 'Sorting',
    timeComplexity: { best: 'O(n log n)', average: 'O(n log n)', worst: 'O(n²)' },
    spaceComplexity: 'O(log n)',
    useCases: ['General sorting', 'Large datasets', 'In-place sorting'],
    difficulty: 'Intermediate'
  },
  {
    name: 'Merge Sort',
    description: 'A stable, divide-and-conquer sorting algorithm that splits the array in half, recursively sorts each half, then merges them.',
    category: 'Sorting',
    timeComplexity: { best: 'O(n log n)', average: 'O(n log n)', worst: 'O(n log n)' },
    spaceComplexity: 'O(n)',
    useCases: ['Linked lists', 'External sorting', 'Stable sorting needed'],
    difficulty: 'Intermediate'
  },
  {
    name: 'Selection Sort',
    description: 'An in-place comparison sorting algorithm that divides the list into a sorted and unsorted region.',
    category: 'Sorting',
    timeComplexity: { best: 'O(n²)', average: 'O(n²)', worst: 'O(n²)' },
    spaceComplexity: 'O(1)',
    useCases: ['Small lists', 'When writes are costly', 'Simple implementation needed'],
    difficulty: 'Beginner'
  },
  {
    name: 'Binary Search',
    description: 'An efficient search algorithm that finds the position of a target value in a sorted array by repeatedly halving the search space.',
    category: 'Searching',
    timeComplexity: { best: 'O(1)', average: 'O(log n)', worst: 'O(log n)' },
    spaceComplexity: 'O(1)',
    useCases: ['Sorted arrays', 'Database indexing', 'Finding insertion positions'],
    difficulty: 'Beginner'
  },
  {
    name: 'Linear Search',
    description: 'A sequential search algorithm that checks each element in a list until the target is found.',
    category: 'Searching',
    timeComplexity: { best: 'O(1)', average: 'O(n)', worst: 'O(n)' },
    spaceComplexity: 'O(1)',
    useCases: ['Unsorted lists', 'Small datasets', 'Linked list search'],
    difficulty: 'Beginner'
  },
  {
    name: 'BFS',
    description: 'Breadth-First Search traverses a graph level by level using a queue, exploring all neighbors before going deeper.',
    category: 'Graph',
    timeComplexity: { best: 'O(V+E)', average: 'O(V+E)', worst: 'O(V+E)' },
    spaceComplexity: 'O(V)',
    useCases: ['Shortest path in unweighted graphs', 'Level-order traversal', 'Social network analysis'],
    difficulty: 'Intermediate'
  },
  {
    name: 'DFS',
    description: 'Depth-First Search traverses a graph by exploring as far as possible along each branch before backtracking.',
    category: 'Graph',
    timeComplexity: { best: 'O(V+E)', average: 'O(V+E)', worst: 'O(V+E)' },
    spaceComplexity: 'O(V)',
    useCases: ['Topological sorting', 'Detecting cycles', 'Maze solving'],
    difficulty: 'Intermediate'
  },
  {
    name: 'Dijkstra',
    description: "Dijkstra's algorithm finds the shortest path from a source node to all other nodes in a weighted graph.",
    category: 'Graph',
    timeComplexity: { best: 'O(E log V)', average: 'O(E log V)', worst: 'O(V²)' },
    spaceComplexity: 'O(V)',
    useCases: ['GPS navigation', 'Network routing', 'Shortest path problems'],
    difficulty: 'Advanced'
  },
  {
    name: 'Fibonacci (DP)',
    description: 'Dynamic programming approach to computing Fibonacci numbers, caching intermediate results to avoid redundant calculations.',
    category: 'Dynamic Programming',
    timeComplexity: { best: 'O(n)', average: 'O(n)', worst: 'O(n)' },
    spaceComplexity: 'O(n)',
    useCases: ['Sequence generation', 'DP introduction', 'Memoization patterns'],
    difficulty: 'Beginner'
  }
];

const quizzes = [
  {
    algorithmId: 'quick_sort',
    question: 'What is the average time complexity of Quick Sort?',
    options: ['O(n)', 'O(n log n)', 'O(n²)', 'O(log n)'],
    correctOptionIndex: 1,
    explanation: 'Quick Sort has an average time complexity of O(n log n) due to its divide-and-conquer approach.'
  },
  {
    algorithmId: 'quick_sort',
    question: 'What is the worst-case time complexity of Quick Sort?',
    options: ['O(n log n)', 'O(n)', 'O(n²)', 'O(1)'],
    correctOptionIndex: 2,
    explanation: 'The worst case occurs when the pivot is always the smallest or largest element (already sorted arrays with poor pivot selection).'
  },
  {
    algorithmId: 'bubble_sort',
    question: 'What is the best-case time complexity of Bubble Sort?',
    options: ['O(n²)', 'O(n log n)', 'O(n)', 'O(1)'],
    correctOptionIndex: 2,
    explanation: 'When the array is already sorted, Bubble Sort with an early exit flag runs in O(n).'
  },
  {
    algorithmId: 'binary_search',
    question: 'Binary Search requires the array to be:',
    options: ['Reversed', 'Sorted', 'Unsorted', 'Random'],
    correctOptionIndex: 1,
    explanation: 'Binary search only works on sorted arrays because it uses comparisons to eliminate half the search space.'
  },
  {
    algorithmId: 'merge_sort',
    question: 'What is the space complexity of Merge Sort?',
    options: ['O(1)', 'O(log n)', 'O(n)', 'O(n²)'],
    correctOptionIndex: 2,
    explanation: 'Merge Sort requires O(n) auxiliary space for merging the sub-arrays.'
  }
];

const badges = [
  { name: 'Bubble Sort Beginner', description: 'Completed the Bubble Sort quiz', tier: 'Bronze', criteria: 'bubble_sort' },
  { name: 'Quick Sort Enthusiast', description: 'Scored 100% on Quick Sort quiz', tier: 'Gold', criteria: 'quick_sort' },
  { name: 'Merge Sort Master', description: 'Completed the Merge Sort quiz', tier: 'Silver', criteria: 'merge_sort' },
  { name: 'Search Specialist', description: 'Completed any search algorithm quiz', tier: 'Silver', criteria: 'binary_search' },
  { name: 'Graph Explorer', description: 'Completed a graph algorithm quiz', tier: 'Gold', criteria: 'bfs' },
  { name: 'Algorithm Adept', description: 'Completed 5 algorithm quizzes', tier: 'Gold', criteria: 'general_5' },
  { name: 'DP Pioneer', description: 'Completed a dynamic programming quiz', tier: 'Silver', criteria: 'fibonacci' }
];

async function seed() {
  try {
    await mongoose.connect(process.env.MONGODB_URI, { dbName: process.env.MONGODB_NAME });
    console.log('✅ Connected to MongoDB for seeding...');

    await Algorithm.deleteMany({});
    await Quiz.deleteMany({});
    await Badge.deleteMany({});

    await Algorithm.insertMany(algorithms);
    console.log('✅ Algorithms seeded');

    await Quiz.insertMany(quizzes);
    console.log('✅ Quizzes seeded');

    await Badge.insertMany(badges);
    console.log('✅ Badges seeded');

    console.log('\n🎉 Database seeded successfully!');
    process.exit(0);
  } catch (err) {
    console.error('❌ Seed error:', err);
    process.exit(1);
  }
}

seed();
