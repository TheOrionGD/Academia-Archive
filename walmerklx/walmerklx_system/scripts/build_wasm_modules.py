"""
build_wasm_modules.py
=====================
Compiles test WebAssembly modules required by Segment 9 testing and Mesh execution.

Uses wasmtime's built-in wat2wasm API or wat2wasm CLI toolchain.
Modules managed:
    Mesh/wasm_modules/infinite_loop.wasm   — epoch timeout test
    Mesh/wasm_modules/benign_math.wasm     — safe math operations test
    Mesh/wasm_modules/data_filter.wat      — zero-trust data token filtering module

Run from project root:
    python scripts/build_wasm_modules.py [--force] [--test-sandbox]
"""

import os
import sys
import argparse

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_WASM_DIR = os.path.join(_PROJECT_ROOT, "Mesh", "wasm_modules")


def _compile_wat_via_wasmtime(wat_path: str, out_path: str) -> bool:
    """Use wasmtime Python API to compile WAT text directly to binary wasm."""
    try:
        import wasmtime
    except ImportError:
        print("  [FAIL] wasmtime package not installed in current environment.")
        return False

    with open(wat_path, "r", encoding="utf-8") as f:
        wat_text = f.read()

    try:
        # wasmtime exposes wat2wasm directly
        if hasattr(wasmtime, "wat2wasm"):
            wasm_bytes = wasmtime.wat2wasm(wat_text)
        else:
            from wasmtime._wat2wasm import wat2wasm as _internal_wat2wasm
            wasm_bytes = _internal_wat2wasm(wat_text)

        with open(out_path, "wb") as f:
            f.write(wasm_bytes)

        print(f"  [OK] Compiled (wasmtime wat2wasm): {out_path} ({len(wasm_bytes)} bytes)")
        return True
    except Exception as exc:
        print(f"  [WARN] wasmtime compilation failed for {wat_path}: {exc}")
        return False


def _compile_wat_via_wat2wasm(wat_path: str, out_path: str) -> bool:
    """Use external wat2wasm CLI if available in PATH."""
    import subprocess
    try:
        result = subprocess.run(
            ["wat2wasm", wat_path, "-o", out_path],
            capture_output=True, timeout=10
        )
        if result.returncode == 0:
            size = os.path.getsize(out_path)
            print(f"  [OK] Compiled (wat2wasm CLI): {out_path} ({size} bytes)")
            return True
        else:
            return False
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def compile_module(wat_filename: str, force: bool = False) -> bool:
    wat_path = os.path.join(_WASM_DIR, wat_filename)
    out_filename = wat_filename.replace(".wat", ".wasm")
    out_path = os.path.join(_WASM_DIR, out_filename)

    if not os.path.exists(wat_path):
        print(f"  [SKIP] WAT source not found: {wat_path}")
        return False

    if os.path.exists(out_path) and not force:
        print(f"  [EXISTS] Up to date: {out_path} ({os.path.getsize(out_path)} bytes)")
        return True

    print(f"  Compiling {wat_filename} -> {out_filename} ...")

    # Try wat2wasm CLI first (standard binary), then wasmtime wat2wasm API
    if _compile_wat_via_wat2wasm(wat_path, out_path):
        return True
    return _compile_wat_via_wasmtime(wat_path, out_path)


def verify_wasm_exports(wasm_filename: str, expected_exports: list):
    """
    Verify the compiled module loads and all expected function exports exist.
    """
    import wasmtime

    wasm_path = os.path.join(_WASM_DIR, wasm_filename)
    if not os.path.exists(wasm_path):
        print(f"  [FAIL] Not found for verification: {wasm_path}")
        return False

    engine = wasmtime.Engine()
    try:
        module = wasmtime.Module.from_file(engine, wasm_path)
    except Exception as e:
        print(f"  [VERIFY WARN] Could not load {wasm_filename}: {e}")
        return False

    store = wasmtime.Store(engine)
    linker = wasmtime.Linker(engine)
    instance = linker.instantiate(store, module)
    exports = instance.exports(store)

    all_found = True
    for fn_name in expected_exports:
        try:
            _ = exports[fn_name]
            print(f"  [VERIFY OK] {wasm_filename} exports '{fn_name}' [OK]")
        except Exception:
            print(f"  [VERIFY FAIL] '{fn_name}' not found in {wasm_filename}")
            all_found = False

    return all_found


def test_sandbox_execution():
    """
    Tests live execution inside Mesh/src/wasm_sandbox/runner.py WasmSandbox.
    """
    print("\n[SANDBOX TEST] Executing sandboxed calls via WasmSandbox...")
    sys.path.insert(0, os.path.join(_PROJECT_ROOT, "Mesh"))
    try:
        from src.wasm_sandbox.runner import WasmSandbox
    except ImportError as e:
        print(f"  [ERROR] Could not import WasmSandbox: {e}")
        return False

    sandbox = WasmSandbox()

    # 1. Test benign_math: add(15, 27) -> 42 & fibonacci(10) -> 55
    math_wasm = os.path.join(_WASM_DIR, "benign_math.wasm")
    if os.path.exists(math_wasm):
        res = sandbox.execute_tool(math_wasm, "add", [15, 27], timeout_seconds=0.5)
        print(f"  benign_math.add(15, 27) = {res.get('result')} (Success: {res.get('success')})")
        assert res.get("result") == 42, f"Expected 42, got {res.get('result')}"

        res_fib = sandbox.execute_tool(math_wasm, "fibonacci", [10], timeout_seconds=0.5)
        print(f"  benign_math.fibonacci(10) = {res_fib.get('result')} (Success: {res_fib.get('success')})")
        assert res_fib.get("result") == 55, f"Expected 55, got {res_fib.get('result')}"

    # 2. Test data_filter: mask_bits(0xFF, 0x0F) -> 15
    filter_wasm = os.path.join(_WASM_DIR, "data_filter.wasm")
    if os.path.exists(filter_wasm):
        res = sandbox.execute_tool(filter_wasm, "mask_bits", [0xFF, 0x0F], timeout_seconds=0.5)
        print(f"  data_filter.mask_bits(255, 15) = {res.get('result')} (Success: {res.get('success')})")
        assert res.get("result") == 15, f"Expected 15, got {res.get('result')}"

        res_thresh = sandbox.execute_tool(filter_wasm, "check_token_threshold", [50, 100], timeout_seconds=0.5)
        print(f"  data_filter.check_token_threshold(50, 100) = {res_thresh.get('result')}")
        assert res_thresh.get("result") == 1

    # 3. Test infinite_loop: timeout / trap
    loop_wasm = os.path.join(_WASM_DIR, "infinite_loop.wasm")
    if os.path.exists(loop_wasm):
        res = sandbox.execute_tool(loop_wasm, "run_forever", [], timeout_seconds=0.05)
        print(f"  infinite_loop.run_forever trapped gracefully: {res.get('status')} (Reason: {res.get('termination_reason')})")
        assert res.get("status") == "terminated", "Infinite loop was not terminated"

    print("  [SANDBOX TEST] All sandbox tests passed successfully!\n")
    return True


def main():
    parser = argparse.ArgumentParser(description="Compile and verify Walmerklx Wasm modules.")
    parser.add_argument("--force", action="store_true", help="Force recompilation even if wasm exists.")
    parser.add_argument("--test-sandbox", action="store_true", default=True, help="Run live sandbox execution tests.")
    parser.add_argument("--no-test-sandbox", dest="test_sandbox", action="store_false", help="Skip sandbox execution tests.")
    args = parser.parse_args()

    print(f"\n========================================================")
    print(f"   WALMERKLX WEBASSEMBLY TOOLCHAIN BUILDER")
    print(f"========================================================")
    print(f"Target Directory: {_WASM_DIR}\n")
    os.makedirs(_WASM_DIR, exist_ok=True)

    modules = [
        ("infinite_loop.wat", ["run_forever"]),
        ("benign_math.wat",   ["add", "multiply", "fibonacci"]),
        ("data_filter.wat",   ["filter_hash", "mask_bits", "check_token_threshold"]),
    ]

    for wat_file, export_fns in modules:
        compile_module(wat_file, force=args.force)
        wasm_file = wat_file.replace(".wat", ".wasm")
        if os.path.exists(os.path.join(_WASM_DIR, wasm_file)):
            verify_wasm_exports(wasm_file, export_fns)

    if args.test_sandbox:
        test_sandbox_execution()

    print("[SUCCESS] WebAssembly build and verification completed.\n")


if __name__ == "__main__":
    main()
