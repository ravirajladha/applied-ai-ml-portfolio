# MLOps Foundations: coverage spec

**Ladder:** L5 · Shipping It › Production ML   ·   **Prerequisites:** ml-basics (train / test, fit / predict), Python functions and dicts, basic Git
**Why it matters for AI/ML:** Training a model is the small part. Most of the work, and most of the failures, sit around it: getting data in, repeating a training run, releasing it safely and keeping it healthy. MLOps is the set of habits that makes this repeatable, and this subject gives the vocabulary (lifecycle, roles, maturity levels, technical debt, environments) that every later production topic builds on.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `what-why` | What MLOps is and why | a notebook model is not a product; MLOps = practices to build, release and run models reliably | what gets automated; reproducibility (same code + data + seed); time from idea to production | MLOps is practices first, tools second; what it cannot fix (wrong problem, bad labels) | debugging two runs that disagree; finding the real bottleneck from release numbers |
| 2 | `ml-vs-software` | ML vs ordinary software: code + data + model | rules written by hand vs behaviour learned from data; three things to track | same code + new data = new model; version all three together; a model can decay with no code change | testing with thresholds instead of exact outputs; why a code review cannot show a behaviour change | reproducing an old model; rollback when data, not code, is the cause |
| 3 | `lifecycle` | The ML lifecycle | the stages (scope, data, model, deploy, monitor) and that it is a loop | each stage needs the one before; iteration is not a straight line; offline evaluation before release | which stage to go back to for a given symptom; offline score vs live result | diagnosing where in the lifecycle a failure began |
| 4 | `roles` | Roles in an ML team | data engineer, ML engineer; one person can wear several hats | domain expert; hand-offs between roles; who must agree on features | "throw it over the wall" and why shared ownership works better | a platform team for many ML teams and its risk; incentives that leave the production outcome unowned |
| 5 | `maturity` | Maturity levels: manual, pipeline automation, CI/CD | what a manual (level 0) process looks like | level 1: an automated training pipeline and continuous training; level 2: CI/CD for the pipeline itself | CI vs CD vs CT; what an automated pipeline needs before it is safe; model age from retrain interval | choosing the right level; over-engineering; what a level does not tell you |
| 6 | `tech-debt` | Hidden technical debt in ML systems | what technical debt is; model code is a small part of the system | glue code, flag combinations from old experiments, a deliberate shortcut as debt that is repaid | entanglement (changing anything changes everything); undeclared consumers; configuration debt; unstable data dependencies | correction cascades; making the consumers of a model's output visible |
| 7 | `ops-family` | DevOps, DataOps, ModelOps, LLMOps | DevOps and CI in one line each | DataOps (tests and automation for data); how MLOps extends DevOps; prompts as versioned artifacts; AIOps is something else | what still needs operating in an LLM app with no training; fixing a data-delivery fault where it starts | what carries over from DevOps unchanged and what breaks |
| 8 | `environments` | Dev vs production environments | dev, staging, production; "works on my machine"; config from environment variables | strings from env vars; layering config; keeping dev away from production tables; personal data in dev copies | fail fast on missing config; dev samples miss rare cases | limits of staging for ML; debugging a result that differs between environments |
| 9 | `first-steps` | Choosing what to build first | start simple: a baseline; a rule as a first version | first habits: version control, a training script, a fixed evaluation set; break-even of automation | end-to-end thin version first; value per effort; the risk of platform-first work | prioritising by evidence of what hurt; time saved vs errors avoided |

## Must-know facts
- MLOps is a set of practices (not one tool) for building, releasing and running ML systems reliably and repeatably.
- An ML system is code + data + model. Changing any one of them changes behaviour, so all three are versioned and tied together.
- The same training code on new data gives a different model. A model's behaviour is learned, not written, so reading the code does not tell you what it will do.
- A model can get worse with no change to its code, because the live data moves away from the training data.
- To reproduce a model you need the code version, the exact data, the parameters, the random seed and the library versions.
- The lifecycle is a loop: scope the problem, collect and prepare data, train and evaluate, deploy, monitor, and go back.
- Evaluate offline on held-out data before release; a good offline score is necessary but does not guarantee a good live result.
- Data scientist: finds the model. Data engineer: builds the data pipelines. ML engineer: turns the model into a reliable service. MLOps / platform engineer: builds the shared tooling.
- Hand-offs between roles are where work is lost; shared ownership of the production result beats "throw it over the wall".
- Google's MLOps maturity model: level 0 is manual, level 1 automates the training pipeline (continuous training), level 2 adds CI/CD for the pipeline itself.
- CI = test and build every change automatically. CD = release what passed automatically. CT = retrain and re-validate the model automatically.
- An automated pipeline needs data validation and model validation gates, otherwise it automates shipping mistakes.
- The right maturity level depends on how many models you run and how often they change; the top level is not the goal for everyone.
- In the paper "Hidden Technical Debt in Machine Learning Systems", the model code is a small box surrounded by much larger supporting systems.
- Entanglement (CACE: changing anything changes everything): features are not independent, so adding, removing or changing one moves the weights of the others.
- Other ML debts: glue code, pipeline jungles, dead experimental code paths, configuration debt, undeclared consumers, unstable data dependencies, feedback loops, correction cascades.
- DevOps joins development and operations with automation (CI/CD, infrastructure as code, monitoring). MLOps adds data and models to that. DataOps applies the same habits to data pipelines. LLMOps applies them to LLM apps.
- In LLMOps the prompt is a versioned artifact, quality is checked with evaluation sets, and cost is paid per token on every request.
- AIOps usually means using AI to help run IT operations. It is not another word for MLOps. ModelOps is a looser, overlapping term, used mostly for governing and running models already in production.
- Dev is for experimenting, staging is a production-like rehearsal, production serves real users. Config and secrets come from the environment, not from the code.
- Environment variables are strings: `bool("False")` is `True`.
- Pin dependency versions so that dev, CI and production run the same libraries.
- Start with the problem, a metric and a simple baseline. Build a thin end-to-end version before perfecting any one stage.
- Automate a step when the time it saves pays back the time it costs to build, or when doing it by hand keeps causing errors.

## Common traps (each one must have at least one question)
- "MLOps means installing a tool" -> it is a way of working; tools only support it.
- "The model is in the notebook, so the project is nearly done" -> most work is still ahead: data pipelines, serving, monitoring.
- "The code did not change, so the model's behaviour did not change" -> new data or drifting inputs change it.
- Versioning only the code -> the model cannot be reproduced without the data and parameters.
- Testing a model with exact expected outputs -> retraining breaks the test; assert a threshold on a fixed evaluation set.
- Treating the lifecycle as a straight line that ends at deployment -> monitoring sends you back to data or scoping.
- A high offline score read as a guaranteed live win -> live data and user behaviour differ.
- The data scientist "throws the model over the wall" -> nobody owns the production result.
- "Level 2 is always the target" -> one model updated twice a year does not need it.
- Automating retraining with no validation gate -> bad data ships a bad model automatically.
- Confusing CI/CD with CT -> CI/CD releases code changes; CT retrains on new data.
- "Model code is most of an ML system" -> it is a small share.
- Removing one feature "safely" -> the other weights shift (entanglement).
- Another team reads your model's scores with a fixed threshold -> your improved model breaks them (undeclared consumer).
- A misspelt config key -> silently ignored, the default is used.
- Every experimental flag left in the code -> the combinations to test double each time.
- "AIOps = MLOps" -> AIOps is AI used for IT operations.
- "LLM apps need no ops because there is no training" -> prompts, evaluation and cost still need versioning and checks.
- `bool(os.environ["DEBUG"])` with the value "False" (or "0") -> True.
- A default for a missing production setting -> production silently uses the dev value; fail fast instead.
- Copying production data with personal details to every laptop -> a privacy risk; mask or sample it.
- "It passed staging, so the model is safe" -> staging lacks real data; check on a small share of live traffic too.
- A small dev sample -> rare categories from production never appear.
- Building a platform before the first model is live -> months with nothing delivered.
- Skipping the baseline -> no way to tell whether the complex model is worth it.

## Interview angle
- **"What is MLOps, in your own words?"** The practices that take a model from a notebook to a reliable service and keep it healthy: version code, data and models; automate training and release with checks; monitor in production; feed what you learn back in. SDE analogy: DevOps, extended to two more moving parts (data and the trained model).
- **"How is an ML system different from normal software?"** Behaviour is learned from data instead of written, so three things change it (code, data, model), tests assert thresholds instead of exact outputs, and it can degrade with no deploy because the world changes.
- **"Describe the maturity levels."** Level 0: everything by hand, the model is handed over as a file, releases are rare. Level 1: the training pipeline is automated and retrains on new data with validation gates. Level 2: the pipeline itself is built, tested and released by CI/CD. Then say which level fits the case in front of you and why.
- **"Name some ML-specific technical debt."** Entanglement (changing one feature moves everything), undeclared consumers of predictions, unstable data dependencies, feedback loops, glue code, pipeline jungles, config debt. Give one concrete fix for each you name: an owner and a version for each input, access control on outputs, config validation.
- **"You join a team with one model in a notebook. What do you build first?"** A baseline and a fixed evaluation set, the code in Git, a training script that runs from start to end, a simple way to release it, and basic monitoring. A thin working path through every stage first; automation where it hurts most next.

## Source material
To be added.
