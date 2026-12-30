# Experiment Tracking & Reproducibility: coverage spec

**Ladder:** L5 · Shipping It › Production ML   ·   **Prerequisites:** ml-splits (train / validation / test), ml-basics (fit, predict, a metric), Python dicts and functions, basic Git (a commit)
**Why it matters for AI/ML:** Training is an experiment, and an experiment nobody can repeat is a rumour. Tracking is the lab notebook of ML: every run leaves a record of what went in (code, data, config, environment, seed) and what came out (metrics, files). With it you can compare runs honestly, explain a result months later and hand a model to someone else. Without it, "the good model from last Tuesday" cannot be rebuilt.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `runs` | Runs, parameters, metrics and artifacts | what a run is; parameter vs metric vs artifact | metric history per step; logging the effective parameters (defaults too); picking the best run from a log | naming metrics by split; logging at the start so crashed runs are kept | metrics are comparable only on the same evaluation rows (and re-scoring an old model on a new split leaks); cost of logging inside the training loop |
| 2 | `reproducible` | What makes a run reproducible | what "reproducible" means; a model file alone is not enough; the commit hash | fingerprinting data with a hash; uncommitted changes make the commit hash a lie | data read as "latest" from a live table; exact vs within-tolerance reproduction; diffing two run records | debugging a result that will not reproduce, one ingredient at a time; what still breaks years later |
| 3 | `seeds` | Seeds and random number generators | what a seed is; same seed, same sequence; a seed does not make a model better | the generator's state moves on; every library has its own generator; one extra random call shifts everything after it | the same seed in every worker; an integer seed vs a shared generator object | seed-to-seed spread as noise; picking the best seed; streams are not promised across library versions |
| 4 | `nondeterminism` | Sources of non-determinism | what non-determinism is; a seed taken from the clock | float rounding (`==` vs a tolerance); order of a set of strings and `sorted` | float addition order; unsorted file listings; per-process hashing changes the order of a set of strings | GPU operations and the determinism vs speed trade-off; last-bit differences across hardware growing during training |
| 5 | `environments` | Environments and pinned dependencies | virtual environment; pinning; `pip freeze`; "works on my machine" | version ranges vs exact pins; transitive dependencies and lock files; comparing version strings | defaults that change between versions; layers below pip (Python, OS libraries, GPU stack) | exact pins vs security upgrades; the declared environment vs the one actually installed |
| 6 | `configs` | Config files, notebooks and scripts | what a config file is; hidden state in notebooks; hard-coded numbers | overriding a base config; stale variables; restart and run all | canonical config hash; shallow merge drops keys; a mistyped key falls back silently; numbers read as strings; log the resolved config | splitting work between notebooks and scripts |
| 7 | `comparing` | Comparing runs and choosing a model honestly | validation picks, test reports; same split and same metric | a baseline run; changing one thing at a time | best-of-many is optimistic (winner's curse); is the gap bigger than the noise (standard error); same metric name, different formula | reporting the best test epoch; preferring the simpler model inside the noise (one-standard-error rule) |
| 8 | `hp-search` | Hyperparameter search bookkeeping | "params" in a tracker are the settings you chose; a trial; counting a grid | log every trial; compute budget arithmetic; a random search with its own seeded generator | a lucky seed vs the mean over seeds; best value on the edge of the range; resuming a search by config key | trials stopped at different budgets; comparing searches of unequal tuning effort |
| 9 | `packaging` | Packaging a model with its signature | what a signature is; what the input example in a model package is for; arrays carry no column names | feature-count checks; validating types at the boundary; the run ID inside the package | silent column-order bugs with arrays; the order of classes in probability outputs | what a signature cannot capture (units, meaning); changing the output contract |

## Must-know facts
- A run is one execution of training code together with its record: parameters (inputs you chose), metrics (numbers measured), artifacts (files produced) and metadata (who, when, which code).
- Parameters are fixed for a run; a metric can be logged many times with a step, which gives a curve.
- Log the effective configuration, including library defaults, because defaults change between versions.
- Five ingredients make a run reproducible: code version, data version, configuration, environment and seed. Losing any one breaks the chain.
- A commit hash describes the code only if there were no uncommitted changes when the run started.
- A hash of the data file (or an immutable snapshot ID) proves two runs trained on the same bytes.
- A seed sets the starting state of a pseudo-random generator: same seed and same sequence of calls give the same numbers.
- Python's `random`, NumPy and PyTorch each have their own generator; seeding one does not seed the others.
- A seed does not make a model better. Different seeds give slightly different scores; that spread is noise to measure, not a knob to tune.
- Floating-point addition is not associative, so a different order of the same additions can change the last digits. Compare rerun metrics with a tolerance, not `==`.
- Iteration order of a set of strings and the order of a directory listing are not fixed: sort before relying on them.
- Some GPU operations are non-deterministic by default; forcing determinism is possible but can cost speed.
- Pin exact versions (`==`) and lock transitive dependencies; record the Python version and, where it matters, the OS and GPU libraries.
- Compare version numbers as numbers, not as strings: "1.10" sorts before "1.9" as text.
- Keep settings in a config, log the final resolved config (after overrides), and fail on unknown keys.
- A notebook keeps hidden state: restart and run all before trusting a result.
- Choose between runs on validation data; touch the test set once, for the chosen run.
- The best of many noisy validation scores is biased upward; the more runs you compare, the larger the bias.
- A difference smaller than the seed-to-seed or sampling noise is not a finding.
- Log every trial of a search, with its budget and seed, not only the winner.
- A model package carries the weights, the signature (input names, types, order; output), an input example, the dependency list and the ID of the run that made it.
- A signature checks names and types, not meaning: units and category spellings need their own tests.

## Common traps (each one must have at least one question)
- "I saved the model file, so the experiment is reproducible" -> the file does not say which data, code, settings or library versions made it.
- Recording the commit hash while files are modified but not committed -> the hash points at code that did not run.
- Training on "whatever is in the table today" -> the same code gives a different model next week.
- "I set a seed, so every random call returns the same number" -> the seed fixes the sequence; each call still moves along it.
- Seeding Python's `random` and expecting NumPy or PyTorch to follow -> each library has its own generator.
- Adding one extra random call before training -> every later random number shifts, so the run changes.
- Giving every data-loading worker the same seed -> all workers produce identical "random" augmentations.
- Passing one shared generator object to several splits -> the second split differs from the first.
- Trying many seeds and reporting the best -> that is tuning on noise.
- Comparing rerun metrics with `==` -> float rounding differs in the last digits; use a tolerance.
- Looping over `set(...)` of strings or `os.listdir(...)` to build a dataset -> the order can change between runs or machines.
- `pandas>=2.0` in requirements -> a fresh install next month gets a different version.
- Pinning only the packages you import -> their dependencies still float; use a lock file.
- Comparing versions as strings -> "1.10.0" < "1.9.0".
- Relying on a library's default hyperparameters without logging them -> an upgrade changes the model silently.
- Running notebook cells out of order -> the result depends on state that the visible code no longer produces.
- `cfg.get("learning_rate", 0.1)` with a mistyped key in the file -> the default is used and nobody notices.
- `base.update(override)` on a nested config -> the whole nested section is replaced and keys vanish.
- Logging the config file but not the command-line overrides -> the record does not match what ran.
- Picking the model by its test score and reporting that same score -> an optimistic number.
- Changing two things between runs -> the gain cannot be assigned to either.
- Calling a 0.3-point gain a win from one seed each -> it is inside the noise.
- Keeping only the best trial of a search -> you cannot see the search space, the failures or how many tries the best score needed.
- Ranking trials that trained for different numbers of epochs -> the comparison is unfair.
- Feeding a model an array with columns in a different order -> no error, wrong predictions.
- Assuming `predict_proba` column 0 is the "positive" class -> columns follow the sorted class labels.

## Interview angle
- **"What do you log for every training run?"** Inputs: commit hash (and whether the tree was clean), data version or hash, the full resolved config including defaults, the environment (lock file or image), the seed. Outputs: metrics per step named by split, final metrics, the model and plots as artifacts. Plus who ran it, when, and on what hardware. SDE analogy: it is a build record; a model with no record is a binary with no source.
- **"A colleague cannot reproduce your result. How do you debug it?"** Diff the two run records ingredient by ingredient: code, data hash, config, environment, seed, hardware. Fix the first one that differs and rerun. If all match, expect small float differences (GPU, thread order) and compare within a tolerance over several seeds.
- **"Is fixing the seed enough for reproducibility?"** No. It fixes one of five ingredients, only for the generators you actually seeded, only for the same library versions, and not for GPU operations that are non-deterministic. And a single seed says nothing about how much the result moves with another seed.
- **"Model B beats model A by 0.4 points. Do you ship B?"** Ask: same data split and metric definition? Chosen on validation, not test? How big is seed-to-seed spread and the standard error for this validation size? How many variants were tried before B? If the gap is inside the noise, prefer the simpler or cheaper model.
- **"Notebooks or scripts?"** Both, for different jobs. Notebooks for exploring and plotting; scripts with a config file for anything that must be rerun, reviewed, scheduled or tracked. Move code into importable functions once it stops changing every minute.
- **"What goes into a model package?"** Weights, the signature (input names, types and order; output shape and meaning), an input example, pinned dependencies, and the run ID so anyone can trace it back to its code, data and metrics.

## Source material
To be added.
