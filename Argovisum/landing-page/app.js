// --- DATA SECTION: Algorithm Portfolio ---
const algorithmsData = [
  { id: 'bubble_sort', name: 'Bubble Sort', category: 'Exchange Sorting', time: 'O(n²)', space: 'O(1)', style: 'Bouncing 3D cube swaps with vertical comparisons.' },
  { id: 'selection_sort', name: 'Selection Sort', category: 'Selection Sorting', time: 'O(n²)', space: 'O(1)', style: 'Highlighting minimal elements and swapping them to front.' },
  { id: 'quick_sort', name: 'Quick Sort', category: 'Divide & Conquer', time: 'O(n log n)', space: 'O(log n)', style: 'Pivoting animations where arrays partition dynamically.' },
  { id: 'merge_sort', name: 'Merge Sort', category: 'Divide & Conquer', time: 'O(n log n)', space: 'O(n)', style: 'Splits 3D bars into separate rows and merges them.' },
  { id: 'binary_search', name: 'Binary Search', category: 'Logarithmic Search', time: 'O(log n)', space: 'O(1)', style: 'Subdivides array with moving Left, Right, and Mid markers.' },
  { id: 'linear_search', name: 'Linear Search', category: 'Sequential Search', time: 'O(n)', space: 'O(1)', style: 'Sequential scanning beam pointing at index values.' },
  { id: 'dijkstra', name: 'Dijkstra', category: 'Graph Traversal', time: 'O(V²)', space: 'O(V)', style: 'Node networks with relaxing edges and path coloring.' },
  { id: 'bfs', name: 'BFS', category: 'Graph Traversal', time: 'O(V + E)', space: 'O(V)', style: 'Radial wave expanding to adjacent vertices.' },
  { id: 'dfs', name: 'DFS', category: 'Graph Traversal', time: 'O(V + E)', space: 'O(V)', style: 'Recursive linear branch exploring with traceback animations.' },
  { id: 'knapsack', name: 'Knapsack', category: 'Dynamic Programming', time: 'O(nW)', space: 'O(nW)', style: 'Grid matrix values updating based on inclusion formulas.' },
  { id: 'fibonacci', name: 'Fibonacci', category: 'Dynamic Programming', time: 'O(n)', space: 'O(n)', style: 'Dynamic bar charts growing step-by-step.' }
];

// Pseudocode definitions matching simulator options
const pseudocodeData = {
  bubble_sort: [
    "fun bubbleSort(arr: IntArray) {",
    "  val n = arr.size",
    "  for (i in 0 until n - 1) {",
    "    for (j in 0 until n - i - 1) {",
    "      if (arr[j] > arr[j + 1]) {",
    "        val temp = arr[j]",
    "        arr[j] = arr[j + 1]",
    "        arr[j + 1] = temp",
    "      }",
    "    }",
    "  }",
    "}"
  ],
  selection_sort: [
    "fun selectionSort(arr: IntArray) {",
    "  val n = arr.size",
    "  for (i in 0 until n - 1) {",
    "    var minIdx = i",
    "    for (j in i + 1 until n) {",
    "      if (arr[j] < arr[minIdx]) {",
    "        minIdx = j",
    "      }",
    "    }",
    "    val temp = arr[minIdx]",
    "    arr[minIdx] = arr[i]",
    "    arr[i] = temp",
    "  }",
    "}"
  ],
  insertion_sort: [
    "fun insertionSort(arr: IntArray) {",
    "  val n = arr.size",
    "  for (i in 1 until n) {",
    "    val key = arr[i]",
    "    var j = i - 1",
    "    while (j >= 0 && arr[j] > key) {",
    "      arr[j + 1] = arr[j]",
    "      j--",
    "    }",
    "    arr[j + 1] = key",
    "  }",
    "}"
  ]
};

// --- INITIALIZATION ---
document.addEventListener('DOMContentLoaded', () => {
  initTabs();
  initFaqs();
  initScrollAnimations();
  initPortfolioTable();
  initSimulator();
});

// --- SCROLL ANIMATIONS (INTERSECTION OBSERVER) ---
function initScrollAnimations() {
  const observerOptions = {
    root: null,
    threshold: 0.1,
    rootMargin: '0px'
  };

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        observer.unobserve(entry.target); // Animate once
      }
    });
  }, observerOptions);

  document.querySelectorAll('.fade-in-section').forEach(section => {
    observer.observe(section);
  });
}

// --- TABS CONTROLLER (ARCHITECTURE EXPLORER) ---
function initTabs() {
  const tabButtons = document.querySelectorAll('.arch-tab-btn');
  const tabContents = document.querySelectorAll('.arch-content');

  tabButtons.forEach(btn => {
    btn.addEventListener('click', () => {
      // Remove active states
      tabButtons.forEach(b => b.classList.remove('active'));
      tabContents.forEach(c => c.classList.remove('active'));

      // Set current active
      btn.classList.add('active');
      const targetId = `tab-${btn.dataset.tab}`;
      const targetContent = document.getElementById(targetId);
      if (targetContent) {
        targetContent.classList.add('active');
      }
    });
  });
}

// --- FAQS ACCORDION CONTROLLER ---
function initFaqs() {
  const faqItems = document.querySelectorAll('.faq-item');

  faqItems.forEach(item => {
    const question = item.querySelector('.faq-question');
    question.addEventListener('click', () => {
      const isActive = item.classList.contains('active');
      
      // Close all other FAQs
      faqItems.forEach(i => i.classList.remove('active'));
      
      // Toggle current
      if (!isActive) {
        item.classList.add('active');
      }
    });
  });
}

// --- PORTFOLIO TABLE FILTER & RENDER ---
function initPortfolioTable() {
  const tbody = document.getElementById('algo-table-body');
  const searchInput = document.getElementById('search-algo');
  
  function getComplexityClass(complexity) {
    if (complexity.includes('n²')) return 'quadratic';
    if (complexity.includes('log')) return 'log';
    if (complexity.includes('n')) return 'linear';
    return 'exponential';
  }

  function renderTable(filterText = '') {
    tbody.innerHTML = '';
    const filtered = algorithmsData.filter(algo => {
      const term = filterText.toLowerCase();
      return (
        algo.name.toLowerCase().includes(term) ||
        algo.category.toLowerCase().includes(term) ||
        algo.time.toLowerCase().includes(term) ||
        algo.style.toLowerCase().includes(term)
      );
    });

    if (filtered.length === 0) {
      tbody.innerHTML = `<tr><td colspan="5" style="text-align: center; color: var(--text-muted);">No matching algorithms found.</td></tr>`;
      return;
    }

    filtered.forEach(algo => {
      const compClass = getComplexityClass(algo.time);
      const row = document.createElement('tr');
      row.innerHTML = `
        <td style="font-weight: 600; color: #fff;">${algo.name}</td>
        <td><span style="color: var(--text-secondary);">${algo.category}</span></td>
        <td><span class="complexity-tag ${compClass}">${algo.time}</span></td>
        <td><span class="complexity-tag">${algo.space}</span></td>
        <td style="font-size: 0.85rem; color: var(--text-secondary);">${algo.style}</td>
      `;
      tbody.appendChild(row);
    });
  }

  // Initial render
  renderTable();

  // Search filter event
  searchInput.addEventListener('input', (e) => {
    renderTable(e.target.value);
  });
}

// --- INTERACTIVE SIMULATOR CORE ---
let simState = {
  algorithm: 'bubble_sort',
  originalArray: [35, 12, 45, 8, 22, 50, 18, 29, 39, 15],
  steps: [],
  currentStepIndex: 0,
  isPlaying: false,
  playInterval: null,
  speedMs: 800
};

function initSimulator() {
  const algoSelect = document.getElementById('algo-select');
  const btnNext = document.getElementById('btn-next');
  const btnPrev = document.getElementById('btn-prev');
  const btnPlayPause = document.getElementById('btn-play-pause');
  const btnReset = document.getElementById('btn-reset');

  // Load initial simulation steps
  generateSimulationSteps();
  renderSimulatorStep();

  // Dropdown select change
  algoSelect.addEventListener('change', (e) => {
    pauseAutoPlay();
    simState.algorithm = e.target.value;
    document.getElementById('current-algo-title').innerText = algoSelect.options[algoSelect.selectedIndex].text;
    generateSimulationSteps();
    simState.currentStepIndex = 0;
    renderSimulatorStep();
  });

  // Next step
  btnNext.addEventListener('click', () => {
    pauseAutoPlay();
    stepForward();
  });

  // Prev step
  btnPrev.addEventListener('click', () => {
    pauseAutoPlay();
    stepBackward();
  });

  // Play/Pause
  btnPlayPause.addEventListener('click', () => {
    if (simState.isPlaying) {
      pauseAutoPlay();
    } else {
      startAutoPlay();
    }
  });

  // Reset
  btnReset.addEventListener('click', () => {
    pauseAutoPlay();
    simState.currentStepIndex = 0;
    renderSimulatorStep();
  });
}

function stepForward() {
  if (simState.currentStepIndex < simState.steps.length - 1) {
    simState.currentStepIndex++;
    renderSimulatorStep();
  } else {
    pauseAutoPlay();
  }
}

function stepBackward() {
  if (simState.currentStepIndex > 0) {
    simState.currentStepIndex--;
    renderSimulatorStep();
  }
}

function startAutoPlay() {
  simState.isPlaying = true;
  document.getElementById('play-icon').innerHTML = `<rect x="6" y="4" width="4" height="16"></rect><rect x="14" y="4" width="4" height="16"></rect>`;
  document.getElementById('play-icon').setAttribute('viewBox', '0 0 24 24');
  
  simState.playInterval = setInterval(() => {
    if (simState.currentStepIndex >= simState.steps.length - 1) {
      pauseAutoPlay();
    } else {
      stepForward();
    }
  }, simState.speedMs);
}

function pauseAutoPlay() {
  simState.isPlaying = false;
  document.getElementById('play-icon').innerHTML = `<polygon points="5 3 19 12 5 21 5 3"></polygon>`;
  if (simState.playInterval) {
    clearInterval(simState.playInterval);
    simState.playInterval = null;
  }
}

// --- STEP GENERATION PIPELINE ---
function generateSimulationSteps() {
  const arr = [...simState.originalArray];
  simState.steps = [];

  if (simState.algorithm === 'bubble_sort') {
    runBubbleSortSimulator(arr);
  } else if (simState.algorithm === 'selection_sort') {
    runSelectionSortSimulator(arr);
  } else if (simState.algorithm === 'insertion_sort') {
    runInsertionSortSimulator(arr);
  }
}

// --- SIMULATION RENDERING PIPELINE ---
function renderSimulatorStep() {
  if (simState.steps.length === 0) return;
  const step = simState.steps[simState.currentStepIndex];

  // 1. Render Visual Bars
  const canvas = document.getElementById('sim-canvas');
  canvas.innerHTML = '';

  step.array.forEach((val, idx) => {
    const barContainer = document.createElement('div');
    barContainer.className = 'sim-bar-container';
    
    let barState = 'default';
    if (step.comparing.includes(idx)) {
      barState = 'comparing';
    } else if (step.pivot === idx) {
      barState = 'pivot';
    } else if (step.sorted.includes(idx)) {
      barState = 'sorted';
    }

    // Heights scaled to fit container (max element is 50, map to height ratio)
    const heightPercentage = (val / 50) * 160 + 20;

    barContainer.innerHTML = `
      <div class="sim-bar ${barState}" style="height: ${heightPercentage}px;"></div>
      <span class="sim-bar-val">${val}</span>
    `;
    canvas.appendChild(barContainer);
  });

  // 2. Render Code Tracer Highlight
  const codeBlock = document.getElementById('code-tracer-block');
  const lines = pseudocodeData[simState.algorithm];
  codeBlock.innerHTML = '';
  
  lines.forEach((lineText, idx) => {
    const lineDiv = document.createElement('div');
    lineDiv.className = 'code-line';
    if (idx === step.lineIndex) {
      lineDiv.classList.add('active');
    }
    // Simple indentation mapping using leading spaces
    const leadingSpaces = lineText.match(/^\s*/)[0].length;
    lineDiv.style.paddingLeft = `${(leadingSpaces * 8) + 8}px`;
    lineDiv.textContent = lineText.trim();
    codeBlock.appendChild(lineDiv);
  });

  // 3. Update Status logs and HUD
  document.getElementById('simulation-log').innerHTML = step.desc;
  
  // Update buttons state
  document.getElementById('btn-prev').disabled = simState.currentStepIndex === 0;
  document.getElementById('btn-next').disabled = simState.currentStepIndex === simState.steps.length - 1;

  // Render a slight telemetry jitter to feel "alive"
  const fpsNode = document.getElementById('hud-fps');
  const randomFps = (59.2 + Math.random() * 0.7).toFixed(1);
  fpsNode.innerText = randomFps;
}

// --- ALGORITHM STEP BUILDER IMPLEMENTATIONS ---

function runBubbleSortSimulator(arr) {
  const n = arr.length;
  // Initial Step
  simState.steps.push({
    array: [...arr],
    comparing: [],
    pivot: -1,
    sorted: [],
    desc: "Initial unsorted array loaded in local workspace memory. Beginning sorting cycle.",
    lineIndex: 0
  });

  let sortedIndices = [];

  for (let i = 0; i < n - 1; i++) {
    simState.steps.push({
      array: [...arr],
      comparing: [],
      pivot: -1,
      sorted: [...sortedIndices],
      desc: `Outer loop iteration ${i + 1}. Sweeping elements index 0 to ${n - i - 1}.`,
      lineIndex: 2
    });

    for (let j = 0; j < n - i - 1; j++) {
      // Comparison step
      simState.steps.push({
        array: [...arr],
        comparing: [j, j + 1],
        pivot: -1,
        sorted: [...sortedIndices],
        desc: `Comparing array values: arr[${j}] (${arr[j]}) with arr[${j+1}] (${arr[j+1]}).`,
        lineIndex: 4
      });

      if (arr[j] > arr[j + 1]) {
        // Swap values
        const temp = arr[j];
        arr[j] = arr[j + 1];
        arr[j + 1] = temp;

        simState.steps.push({
          array: [...arr],
          comparing: [j, j + 1],
          pivot: -1,
          sorted: [...sortedIndices],
          desc: `Swapping values: ${temp} is larger than ${arr[j]}, shifting to right.`,
          lineIndex: 6
        });
      }
    }
    // Mark last element of pass as sorted
    sortedIndices.push(n - i - 1);
    simState.steps.push({
      array: [...arr],
      comparing: [],
      pivot: -1,
      sorted: [...sortedIndices],
      desc: `Value ${arr[n - i - 1]} locked at index ${n - i - 1} as sorted boundary.`,
      lineIndex: 2
    });
  }
  
  // All elements are sorted
  sortedIndices = Array.from({length: n}, (_, i) => i);
  simState.steps.push({
    array: [...arr],
    comparing: [],
    pivot: -1,
    sorted: sortedIndices,
    desc: "Bubble Sort execution complete. All virtual node hierarchies consolidated.",
    lineIndex: 11
  });
}

function runSelectionSortSimulator(arr) {
  const n = arr.length;
  simState.steps.push({
    array: [...arr],
    comparing: [],
    pivot: -1,
    sorted: [],
    desc: "Initial array loaded. Beginning Selection Sort sweep operations.",
    lineIndex: 0
  });

  let sortedIndices = [];

  for (let i = 0; i < n - 1; i++) {
    let minIdx = i;
    simState.steps.push({
      array: [...arr],
      comparing: [i],
      pivot: minIdx,
      sorted: [...sortedIndices],
      desc: `Setting current minimum pivot at index ${i} (${arr[i]}).`,
      lineIndex: 3
    });

    for (let j = i + 1; j < n; j++) {
      simState.steps.push({
        array: [...arr],
        comparing: [j],
        pivot: minIdx,
        sorted: [...sortedIndices],
        desc: `Scanning: comparing value at index ${j} (${arr[j]}) with current min (${arr[minIdx]}).`,
        lineIndex: 5
      });

      if (arr[j] < arr[minIdx]) {
        minIdx = j;
        simState.steps.push({
          array: [...arr],
          comparing: [],
          pivot: minIdx,
          sorted: [...sortedIndices],
          desc: `New minimum value discovered: ${arr[minIdx]} at index ${minIdx}.`,
          lineIndex: 6
        });
      }
    }

    if (minIdx !== i) {
      const temp = arr[i];
      arr[i] = arr[minIdx];
      arr[minIdx] = temp;
      
      simState.steps.push({
        array: [...arr],
        comparing: [i, minIdx],
        pivot: minIdx,
        sorted: [...sortedIndices],
        desc: `Swapping values: minimum element ${arr[i]} moved to sorted boundary index ${i}.`,
        lineIndex: 11
      });
    }

    sortedIndices.push(i);
  }

  sortedIndices = Array.from({length: n}, (_, i) => i);
  simState.steps.push({
    array: [...arr],
    comparing: [],
    pivot: -1,
    sorted: sortedIndices,
    desc: "Selection Sort completed. Grid and nodes fully aligned in space.",
    lineIndex: 14
  });
}

function runInsertionSortSimulator(arr) {
  const n = arr.length;
  simState.steps.push({
    array: [...arr],
    comparing: [],
    pivot: -1,
    sorted: [0],
    desc: "Initial array loaded. Index 0 assumed sorted base. Beginning Insertion Sort.",
    lineIndex: 0
  });

  let sortedIndices = [0];

  for (let i = 1; i < n; i++) {
    const key = arr[i];
    let j = i - 1;

    simState.steps.push({
      array: [...arr],
      comparing: [i],
      pivot: i,
      sorted: [...sortedIndices],
      desc: `Setting insertion key: ${key} at index ${i}. Scanning sorted segment.`,
      lineIndex: 4
    });

    while (j >= 0 && arr[j] > key) {
      arr[j + 1] = arr[j];
      
      simState.steps.push({
        array: [...arr],
        comparing: [j, j + 1],
        pivot: -1,
        sorted: [...sortedIndices].filter(idx => idx !== j + 1),
        desc: `Shifting value ${arr[j]} right: since it is larger than insertion key ${key}.`,
        lineIndex: 6
      });
      j--;
    }
    arr[j + 1] = key;
    
    // Add current index to sorted tracking
    if (!sortedIndices.includes(i)) {
      sortedIndices.push(i);
    }

    simState.steps.push({
      array: [...arr],
      comparing: [j + 1],
      pivot: -1,
      sorted: [...sortedIndices],
      desc: `Inserted key value ${key} into correct position at index ${j + 1}.`,
      lineIndex: 9
    });
  }

  sortedIndices = Array.from({length: n}, (_, i) => i);
  simState.steps.push({
    array: [...arr],
    comparing: [],
    pivot: -1,
    sorted: sortedIndices,
    desc: "Insertion Sort successfully completed. Visual model updated.",
    lineIndex: 11
  });
}
