;; infinite_loop.wat
;; A WebAssembly module with an infinite loop to test epoch-based
;; execution timeout enforcement in WasmSandbox.
;;
;; When loaded by runner.py with epoch_interruption=True and
;; store.set_epoch_deadline(1), the engine will raise a wasmtime.Trap
;; after one epoch tick, terminating the function.

(module
  ;; Exported function: enters an infinite loop immediately.
  ;; Wasmtime's epoch interruption will terminate it.
  (func $run_forever (export "run_forever")
    (block $break
      (loop $loop
        ;; Unconditional branch back to loop top — infinite loop.
        br $loop
      )
    )
  )

  ;; Benign exported function for comparison testing.
  (func $add (export "add") (param i32 i32) (result i32)
    local.get 0
    local.get 1
    i32.add
  )
)
