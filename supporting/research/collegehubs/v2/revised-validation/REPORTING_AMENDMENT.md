# Reporting interruption, 9 December 2026

The first finish.py invocation completed the boundary analyzer, the full recovery workload and analyzer, and the guard suite. Its console-print statement then raised UnicodeEncodeError because Windows cp1252 could not encode the test reporter's triangle symbol. The captured guard output showed 11 passes and zero failures, and is retained as guards-initial.txt. validation.json had not yet been written.

The runner was changed to use UTF-8 output and an explicit TAP reporter. It accepts an existing recovery run path so completed database workloads need not be repeated. Boundary and recovery analyses were recomputed on the same recorded runs. The guard suite was executed once more to record an unambiguous process exit code and TAP artifact. This is a reporting/setup interruption, not a failed system experiment. Production sources and the frozen harnesses were unchanged.
