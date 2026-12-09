;; benign_math.wat — A real WebAssembly module for benign workload testing.
;; Exports: add(i32, i32) -> i32   Used to verify real Wasmtime execution.
;; Compile with: wat2wasm benign_math.wat -o benign_math.wasm
(module
  (func $add (export "add") (param i32 i32) (result i32)
    local.get 0
    local.get 1
    i32.add)
  (func $multiply (export "multiply") (param i32 i32) (result i32)
    local.get 0
    local.get 1
    i32.mul)
  (func $fibonacci (export "fibonacci") (param i32) (result i32)
    (local $a i32)
    (local $b i32)
    (local $c i32)
    (local $i i32)
    local.get 0
    i32.const 0
    i32.le_s
    if
      i32.const 0
      return
    end
    local.get 0
    i32.const 1
    i32.eq
    if
      i32.const 1
      return
    end
    i32.const 0
    local.set $a
    i32.const 1
    local.set $b
    i32.const 2
    local.set $i
    block $break
      loop $loop
        local.get $i
        local.get 0
        i32.gt_s
        br_if $break
        local.get $a
        local.get $b
        i32.add
        local.set $c
        local.get $b
        local.set $a
        local.get $c
        local.set $b
        local.get $i
        i32.const 1
        i32.add
        local.set $i
        br $loop
      end
    end
    local.get $b)
)
