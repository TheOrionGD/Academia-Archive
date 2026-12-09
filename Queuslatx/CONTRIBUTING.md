# Contributing to Queuslatx

Thank you for your interest in contributing to **Queuslatx**!

## Prerequisites

- **GCC** (C compiler)
- **GNU Make**

## Development Setup

```bash
git clone https://github.com/TheOrionGD/Queuslatx.git
cd Queuslatx
make
./waiting_list
```

## Coding Standards

- Keep module boundaries clean (`src/seat.c`, `src/queue.c`, `src/file_io.c`, `src/main.c`).
- Ensure code compiles cleanly with `gcc -Wall -Wextra -g` (and target `-std=c11 -Wall -Wextra -Wpedantic -Werror` per [IMPLEMENTATION_PLAN.txt](IMPLEMENTATION_PLAN.txt)).
- Free all dynamically allocated memory (`freeSeatList()`, `freeQueue()`) before exiting.

## Pull Request Process

1. Fork the repository and create a feature branch (e.g., `fix/csv-escaping` or `feat/input-helpers`).
2. Build and test your changes locally with `make clean && make`.
3. Update relevant documentation (`README.md`, `TASK.md`, `CHANGELOG.md`) if behavior changes.
4. Submit a pull request with a clear description of the change.
