# Autoencoders & Generative Models: coverage spec

**Ladder:** Stage 2 · Deep Learning Fundamentals › Architectures in Depth   ·   **Prerequisites:** dl-neuron, dl-loss-gd, dl-training (layers, a loss, backpropagation), ml-types (generative vs discriminative classifiers), ml-dimred (PCA and reconstruction), NumPy basics
**Why it matters for AI/ML:** Image, audio and video generators are built from a small set of ideas: compress and rebuild (autoencoder), make the code space samplable (VAE), train against a judge (GAN), learn to remove noise (diffusion). Knowing what each one optimises explains its strengths, its typical failures and how to evaluate it, which is what interviews and real projects ask about. Text generation by language models is covered in tf-generation, not here.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `generative-idea` | What generative means | noise in, sample out; no labels needed; learn a distribution, then sample from it | conditional generation; a fitted bell curve produces values that were never in the data | models that can only sample vs models that can also score an input; copying the training set is not the goal | what a likelihood loss pushes a model towards (cover everything) |
| 2 | `autoencoder` | The autoencoder and its bottleneck | the input is its own target; mean squared reconstruction error; encoder and decoder | shapes through an encoder and decoder; parameter count; a full-width code can copy; tied to its training data | squared error prefers a blurry rebuild to a sharp, shifted one | a one-number code with powerful networks memorises an index |
| 3 | `ae-variants` | Denoising and sparse autoencoders, anomaly detection | denoising: noisy in, clean target; a badly rebuilt input is suspicious; thresholding errors | train on normal data only; the sparsity penalty in numbers; why denoising cannot copy; the name sparse | setting the threshold from held-out normal data; anomalies hiding in the training data | simple unseen inputs that rebuild well and are missed |
| 4 | `latent-space` | Latent spaces | the word latent; a midpoint of two codes; blend codes, not pixels | a point part-way between two codes; holes in a plain autoencoder's space; pixel average vs code average | a feature as a direction (code arithmetic); no distribution to sample codes from | a straight-line midpoint is shorter than its ends in a Gaussian latent space |
| 5 | `vae` | The variational autoencoder (VAE) | the encoder outputs a mean and a spread; generating with the decoder alone; `z = mu + sigma * eps` | KL term in numbers (0 at the standard normal, grows with the mean); the two loss terms in words; what happens without the KL term | why the reparameterisation trick is needed; log-variance and `exp`; why samples are blurry | posterior collapse; the weight on the KL term as a trade-off |
| 6 | `gan` | GANs: generator and discriminator | the discriminator's job; the generator's name; the generator never sees real data directly | the discriminator's loss in numbers; what the generator's loss rewards; only the generator is kept | the loss when the discriminator outputs 0.5 everywhere; the target label in a generator step | the slope of `log(1 - d)` vs `-log(d)` when `d` is near 0 (non-saturating loss) |
| 7 | `gan-failures` | GAN failure modes | mode collapse by name; a falling generator loss is not progress; counting the kinds produced | a discriminator that wins too early; fixed-noise sample grids; fooling the judge with little variety | why the loss allows mode collapse; why two-player training can circle | simultaneous gradient steps spiralling outwards; which change goes at the cause when the discriminator dominates |
| 8 | `diffusion` | Diffusion in outline | forward process adds noise in small steps; it has no weights; the network predicts the noise | share of signal left after n steps; the cost of sampling in network calls | jumping straight to step t; stable because it is regression with a fixed target; one shared network told the step | why many small steps and not one big jump |
| 9 | `evaluation` | Evaluating generated samples | why accuracy does not apply; fidelity vs diversity; FID is a distance, lower is closer | what FID compares; a one-feature version in numbers; nearest-neighbour memorisation check; blind human comparison | FID depends on the sample count; separate fidelity and coverage scores | copying the training set gives an excellent FID |
| 10 | `choosing` | Choosing among the families | one-pass sampling; which model has an encoder; which family samples by repeated denoising | a latency budget; which family is a two-player game; picking a family from the strengths a project needs | which family's weak point is harmless for stated needs; which family gives a likelihood bound | diffusion in an autoencoder's latent space: the gain and the cost; why a GAN is sharp and a VAE covers more |

(Each cell says what is tested at that level, or "—" if that level doesn't apply.)

## Must-know facts
- A generative model learns the distribution of the data and can sample new examples from it. Random numbers go in; that is why each sample differs.
- No labels are needed. A conditional model additionally takes a request (class, caption) and samples something that fits it.
- An autoencoder = encoder + code + decoder, trained to output its own input. The loss is the reconstruction error.
- The bottleneck forces the network to keep what inputs have in common. A code as wide as the input, with no other restriction, can copy.
- A low reconstruction error does not prove useful features: wide codes copy, and powerful networks memorise.
- A denoising autoencoder gets a corrupted input and a clean target. A sparse autoencoder penalises code activity so only a few units fire per input.
- Anomaly detection: train on normal data, score by reconstruction error, set the threshold from held-out normal data. It fails when anomalies are rebuilt well: the error measures how hard an input is to rebuild, not only how unusual it is.
- The latent space is the space of codes. Interpolating codes and decoding gives in-between outputs; averaging pixels gives an overlay.
- A plain autoencoder's latent space has holes and no known distribution of codes, so it cannot be sampled reliably.
- A VAE's encoder outputs a mean and a spread per code dimension. The loss is a reconstruction term plus a KL term that keeps each code distribution near the standard normal. Its negative is the ELBO, a lower bound on the log-likelihood.
- The reparameterisation trick writes `z = mu + sigma * eps` with `eps` from N(0, 1), so the sample is differentiable in `mu` and `sigma`.
- VAE samples tend to be blurry because a pixel-wise loss is minimised by the average of the plausible outputs.
- A GAN has a generator (noise to sample) and a discriminator (real or fake). The generator learns only through the discriminator's gradient.
- Discriminator loss: `-log(D(real)) - log(1 - D(fake))`. When it cannot tell real from fake it outputs 0.5 and the loss is `2 * log(2)`, about 1.39.
- GAN failures: mode collapse, a discriminator that wins too early (no gradient for the generator), oscillation, and no likelihood to monitor.
- Diffusion: a fixed forward process adds noise in many small steps; one network, told the step, learns to predict the noise; sampling starts from pure noise and reverses the chain.
- Diffusion trains stably (regression on a fixed target) and samples slowly (many network calls per sample).
- Generated samples are judged for fidelity (each looks real) and diversity (together they cover the data). FID is a distance between feature statistics of real and generated sets; lower is closer.
- FID numbers are comparable only with the same sample count and feature network, and FID does not detect memorisation.
- Choosing: VAE = stable, one pass, encoder, likelihood bound, blurry. GAN = one pass, sharp, unstable, may drop modes. Diffusion = stable, good coverage and quality, slow to sample.

## Common traps (each one must have at least one question)
- "A generative model needs labels" -> the data itself is the training signal.
- "A model that reproduces its training images is a good generator" -> that is memorisation.
- "Low reconstruction error means good features" -> a full-width code copies; powerful networks memorise an index.
- "Squared error rewards sharp output" -> it prefers a smeared answer to a sharp one that is slightly off.
- Training the anomaly detector on data that contains anomalies -> it learns to rebuild them and they score low.
- "Every anomaly has a high reconstruction error" -> simple unseen inputs can be rebuilt well.
- Setting the anomaly threshold from training errors or at 0.5 -> use held-out normal data.
- Decoding a random code from a plain autoencoder -> most codes land in holes.
- "Averaging two images' pixels is interpolation" -> it gives an overlay; interpolate the codes.
- Switching off the KL term -> spreads shrink to zero and the VAE becomes a plain autoencoder.
- KL term at zero and identical reconstructions -> posterior collapse: the code carries nothing.
- "The generator sees real images" -> only the discriminator does.
- "A falling generator loss means better images" -> it only says the current discriminator is fooled.
- "A stronger discriminator always helps the generator" -> a perfect one gives almost no gradient.
- Minimising `log(1 - d)` early in training -> the slope is tiny when `d` is near 0; use `-log(d)`.
- "Sharp samples mean the GAN is healthy" -> it may have collapsed to a few kinds.
- "Diffusion sampling starts from a training image" / "one network per step" -> it starts from noise, with one shared network.
- Comparing FID numbers computed from different sample counts -> the estimate depends on the count.
- "A great FID means a great generator" -> copies of the training set score best of all.
- "Every generative model gives a probability for an input" -> a plain GAN gives none; a VAE gives a bound.

## Interview angle
- **"What is an autoencoder and why the bottleneck?"** A network trained to rebuild its input through a narrow code. The narrowness forces it to keep the structure most inputs share; without a restriction it can copy. Uses: compression, denoising, anomaly scores, features.
- **"How does a VAE differ from a plain autoencoder?"** The encoder outputs a distribution (mean and spread), a code is sampled with `z = mu + sigma * eps`, and a KL term keeps the codes near a standard normal. The latent space then has no holes and can be sampled; the cost is blurrier output.
- **"Explain a GAN and why it is hard to train."** A generator maps noise to samples; a discriminator classifies real vs fake; each is trained against the other. There is no single loss going down, so training can oscillate, the generator can collapse to a few modes, and a too-strong discriminator starves the generator of gradient.
- **"How does a diffusion model generate?"** Training: add known noise to an image at a random step, ask the network to predict that noise. Sampling: start from pure noise and denoise step by step. Stable to train, slow to sample.
- **"How do you evaluate a generator?"** Fidelity and diversity, separately if possible; FID as a set-level distance computed like-for-like; blind human comparison; a nearest-neighbour check for memorisation.

## Source material
To be added.
