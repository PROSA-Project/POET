# POET: A Foundational Response-Time Analysis Tool

POET is the first implementation of a _foundational response-time analysis_. Both the tool and the approach are discussed in detail in an [ECRTS 2022 paper](https://drops.dagstuhl.de/opus/volltexte/2022/16336/pdf/LIPIcs-ECRTS-2022-19.pdf). 

Given a YAML description of a workload of sporadic or periodic real-time tasks on a uniprocessor, POET computes a response-time bound for each task. It then generates a [Rocq proof](https://rocq-prover.org/) that the bound is correct. These *proof-carrying response-time bounds* can be verified independently of the tool that computed them.

There are two primary benefits to the foundational approach realized by POET:

1. *Trustworthy* results based on a small [TCB](https://en.wikipedia.org/wiki/Trusted_computing_base) containing only standard tools: Neither the underlying theory nor the implementation of the response-time analysis (i.e., POET itself) must be trusted. Only the Rocq toolchain and its dependencies form the TCB.

2. *Explainable* results: the generated certificates are designed for readability and can be explored by a human to any desired degree of scrutiny, up to the axioms of the underlying logic.

Please see [the paper](https://drops.dagstuhl.de/opus/volltexte/2022/16336/pdf/LIPIcs-ECRTS-2022-19.pdf) for an in-depth explanation of these benefits. 

## Citation

When using POET for academic work, please cite the following paper:

- M. Maida, S. Bozhko, and B. Brandenburg, “[Foundational Response-Time Analysis as Explainable Evidence of Timeliness](https://drops.dagstuhl.de/opus/volltexte/2022/16336/pdf/LIPIcs-ECRTS-2022-19.pdf)”, Proceedings of the 34th Euromicro Conference on Real-Time Systems (ECRTS 2022), pp. 19:1–19:25, July 2022.


## Installation

POET requires two sets of dependencies: 

1. A working Python installation with the [`uv` package manager](https://docs.astral.sh/uv/) in place, to run POET itself (it is a Python script launched via `uv`). 
2. A working Rocq toolchain with the [Prosa framework](https://prosa.mpi-sws.org) installed, to compile and check the generated certificates.

### Python Dependencies

POET requires Python 3.12 or later. This repository pins Python 3.14.0 for use with `uv`.

Additionally, the following four Python packages are required:

- [PyYAML](https://pypi.org/project/PyYAML/)
- [pydantic](https://pypi.org/project/pydantic/)
- [pyRTA](https://pypi.org/project/response-time-analysis/)
- [joblib](https://pypi.org/project/joblib/)

The Python dependencies will be installed automatically by `uv` and do not have to be managed manually.

### Rocq Toolchain

POET v0.4 uses [Prosa v0.7](https://prosa.mpi-sws.org/releases/v0.7/) and its refinements to compile and verify certificates. The tested toolchain uses Rocq 9.2.0, Mathematical Components 2.6.0, and OCaml 4.14.4.

After [installing and initializing opam](https://opam.ocaml.org/doc/Install.html), create a switch and install the refinements package. It pulls in Prosa and the required dependencies.

```sh
opam switch create Prosa-v0.7 4.14.4
eval "$(opam env --switch=Prosa-v0.7)"
opam repo add rocq-released https://rocq-prover.org/opam/released
opam update
opam install "rocq-prosa-refinements=0.7"
```

In a new shell, run `eval "$(opam env --switch=Prosa-v0.7)"` to activate the toolchain again.


## Usage

Run POET from the repository root with a YAML workload. For example, the following command analyzes the workload from the paper, generates certificates, and checks them with Rocq.

```sh
./poet -c -s examples/paper.yaml
```

- By default, POET writes proofs to a `certificates/` folder next to the input file. Use `-o DIR` to choose another folder. POET creates it if needed.
- The `-c` flag removes old certificates, build artifacts, and `_CoqProject` from the output folder before generation. Use a dedicated output folder since cleanup also removes other files with matching extensions, including `.v` and `.sh`.
- The `-s` flag saves the statistics printed after verification to `stats.yaml` next to the input file or in the folder specified by `-o`.
- The `-v` flag limits `rocq check` to the generated certificates. Omit it to check their dependencies as well.

### Generating a Rocq project

Use `-P` (`--project`) to write a `_CoqProject` file listing the generated proofs. Combine it with `-n` to defer compilation and verification. For example, to generate a project and compile it separately with Make, run

```sh
./poet -c -n -P -o /tmp/certificates examples/paper.yaml
(cd /tmp/certificates && rocq makefile -f _CoqProject -o Makefile && make)
```

If you have a locally compiled Prosa checkout with the refinements, pass its root with `-p` (`--prosa`). POET resolves relative paths from the directory where you invoke it and records the absolute path in `_CoqProject` when you use `-P`.

```sh
./poet -c -P -p "../Prosa checkout" examples/fp-edf.yaml
```

Run `./poet -h` to see all supported options.

## Input File Format

POET operates on a straightforward [YAML](https://en.wikipedia.org/wiki/YAML) schema that defines the workload to be analyzed.

Consider the example given in Listing 1 of the paper:

```yaml
scheduling policy: FP   # fixed-priority
preemption model:  FP   # fully-preemptive
task set:

- id: 1
  worst-case execution time: 50
  arrival curve: [220,[[1,1],[105,2]]]
  deadline: 100
  priority: 2

- id: 2
  worst-case execution time: 10
  period: 30
  deadline: 100
  priority: 1
```

The format works as follows. There are three top-level keys:

- `scheduling policy`: this key defines which scheduling policy to assume. Currently supported policies:
    * `FP` — fixed-priority scheduling
    * `EDF` — earliest-deadline-first scheduling
- `preemption model`: this key specifies the preemption model of the workload. Currently supported preemption models:
    * `FP` — fully preemptive scheduling (i.e., jobs can be preempted at any time)
    * `NP` — fully non-preemptive scheduling (i.e., jobs run to completion after commencing execution)
- `task set`: this key holds the list of tasks that comprise the workload.

Each task is specified with the following keys:

- `id`: a unique ID that identifies the task in the output.
- `worst-case execution time`: The task's WCET, i.e., the maximum amount of processor service required to complete a single job.
- Specify exactly one arrival model per task.
    * `period` gives the period of a periodic task.
    * `min interarrival` gives the minimum separation between successive releases of a sporadic task.
    * `arrival curve`: specify an arrival-curve prefix that describes the maximum number of activations in any interval. The arrival-curve prefix is specified by a tuple `(HORIZON, LIST-OF-STEPS)`. For example, in the above listing, task 1 is specified with a horizon of 220 and steps at 1 and 105. See the paper for details.
- `deadline`: The relative deadline of the task.
- `priority`: The fixed priority of the task (irrelevant under EDF). The interpretation is that a numerically higher value indicates higher priority (e.g., as it is the case with Linux's `SCHED_FIFO` scheduler).


It is expected that future work will extend the input format as needed to accommodate more advanced RTAs.

## Output

For `examples/paper.yaml`, POET compiles the task set and two task proofs with `rocq compile`.

```text
Compiling task_set.v...
Compiling tsk01.v...
Closed under the global context
Compiling tsk02.v...
Closed under the global context
```

POET then runs `rocq check` on each compiled file. The following excerpt shows the first context summary with Rocq 9.2 and MathComp 2.6. The list of axioms is abbreviated.

```text
Verifying task_set.vo...

CONTEXT SUMMARY
===============

* Theory: Set is predicative

* Theory: Rewrite rules are not allowed

* Axioms:
    mathcomp.algebra.mxalgebra.diffmx.body
    Stdlib.Arith.PeanoNat.Nat.PrivateImplementsBitwiseSpec.land_spec
    mathcomp.finite_group.perm.perm.body
    Stdlib.Arith.PeanoNat.Nat.PrivateImplementsBitwiseSpec.lor_spec
    mathcomp.boot.fintype.FiniteNES.Finite.enum.unlock
    ...
    Stdlib.Logic.ProofIrrelevance.proof_irrelevance
    ...

* Constants/Inductives relying on type-in-type: <none>

* Constants/Inductives relying on unsafe (co)fixpoints: <none>

* Inductives whose positivity is assumed: <none>
```

The entries starting with `mathcomp.*`, `Corelib.*`, and `Stdlib.*` come from Mathematical Components and the Rocq libraries. Many describe [module interfaces](https://github.com/rocq-prover/rocq/wiki/ModuleSystemTutorial). CoqEAL uses the proof irrelevance axiom `Stdlib.Logic.ProofIrrelevance.proof_irrelevance`. The full summaries for this example list no axioms from Prosa or the generated certificates.

Finally, POET prints the workload characteristics, runtime, and per-task results. For each task, `R` is the response-time bound, `L` is the busy-window length bound, and `SS` counts the search points. The `rocq compile` and `rocq check` columns give the compilation and verification times in seconds. Timings vary by machine.

```text
####### PROBLEM INSTANCE STATS #######
Number of tasks   : 2
Task set util.    : 0.79
Avg numerical mag : 85

#######      TIME STATS       #######
Poet              : 0.00 s
rocq compile      : 10.14 s
rocq check        : 5.33 s
Other             : 0.00 s
Total             : 15.47 s

#######     TASKS STATS       #######
tsk01    | R : 50 | L : 50 | SS: 2 | rocq compile : 4.018931 | rocq check : 1.698581
tsk02    | R : 60 | L : 80 | SS: 3 | rocq compile : 3.778764 | rocq check : 1.738707
```

Please refer to the paper for an intuitive explanation of how to interpret the generated certificates.


## Credits and Contact

POET was originally developed by Marco Maida and Sergey Bozhko. It is now maintained by the [Prosa project](https://prosa.mpi-sws.org). Please contact the Prosa maintainers for any questions, suggestions, or patches, or open an issue on GitLab. 

Merge requests welcome! 

## License

POET is free software and distributed under a BSD 2-Clause license.
