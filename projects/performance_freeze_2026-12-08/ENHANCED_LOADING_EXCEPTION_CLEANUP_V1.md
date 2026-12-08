# Enhanced Loading Exception Cleanup V1

Target: Enhanced Loading 2.2 on Barotrauma 1.15.34.1.

Authority:
`enhanced_exception_cleanup_v1/RESULT.json`

## Reproduced mechanism

A controlled cloud fault injection targeted the exact public static method patched by Enhanced Loading:

`Level.Generate(LevelData, bool, Location, Location)`

The probe ordering was:
1. Priority.First prefix records the pre-generation GC latency mode.
2. Enhanced Loading's normal `MemoryManager.StartCleanup` prefix runs.
3. Priority.Last test prefix records the mode and throws `QYZ_ENLO_FAULT_INJECTION`.
4. A Harmony finalizer records the mode before any test cleanup.

Observed:
- before: `Interactive`;
- immediately before injected exception: `SustainedLowLatency`;
- finalizer after exception: `SustainedLowLatency`;
- injected exception type: `System.InvalidOperationException`;
- server remained command-responsive after the fault;
- zero hard package/compiler errors.

The isolated probe then invoked Enhanced Loading's own public `MemoryManager.EndCleanup()` only to clean the test process:
- after explicit cleanup: `Interactive`.

Machine result:
- `valid=true`;
- `postfix_exception_cleanup_gap_confirmed=true`;
- `probe_cleanup_restored_original_mode=true`.

## Meaning

Enhanced Loading 2.2 relies on an ordinary Harmony postfix to call `EndCleanup()`.

On this injected exception path, the ordinary postfix does not restore the GC state before finalizers execute.

Therefore a failed/cancelled level generation can leave:
- `GCSettings.LatencyMode=SustainedLowLatency`;
- Enhanced Loading's internal memory-management session active;
- its Gen0 pacemaker eligible to keep running;

until another cleanup path or plugin Dispose eventually executes.

This is a **real exception-path lifecycle defect**.

It is **not** evidence that the user's prior complete freeze was caused by Enhanced Loading.

## Narrow hardening

A support package is implemented at:

`enhanced_exception_hardening/`

It patches only the same `Level.Generate` with a Harmony finalizer.

Behavior:
- successful generation: no action;
- exception: resolve Enhanced Loading's public `FastLoadMod.MemoryManager.EndCleanup()`, invoke it, preserve/return the original exception.

It does not replace generation and does not alter Enhanced Loading's normal optimization path.

## Promotion policy

Enhanced Loading remains a MAIN candidate because:
- normal load/lifecycle is clear;
- fixed-seed semantics are equal;
- normal performance paths remain valuable;
- the defect is narrow and has a narrow cleanup remedy.

The cleanup hardening must be fault-injection validated before becoming part of the recommended default composition.

Prior complete freeze: **F0 / UNATTRIBUTED**.
