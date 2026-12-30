# Dimensionality Reduction: coverage spec

**Ladder:** ML Fundamentals › Algorithms in Depth   ·   **Prerequisites:** ml-types (supervised vs unsupervised), ml-data (features, scaling, train/test split), ml-models (the PCA overview), NumPy arrays, mean and variance
**Why it matters for AI/ML:** Real data arrives with hundreds or thousands of columns: pixels, word counts, embeddings, sensor readings. Distances, memory, training time and plots all suffer as columns grow. Knowing how PCA, LDA, t-SNE/UMAP and feature selection work, and where each one misleads, lets you shrink data without quietly throwing away the signal or fooling yourself with a pretty picture.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `why-reduce` | Why reduce dimensions | benefits (speed, memory, pictures); cells multiply per feature; a 2-D picture loses information | why distances concentrate (variation / size shrinks like 1/sqrt(d)); memory of an embedding index; share of cells a dataset can fill | almost every point is near a border; noise features swamp a distance | intrinsic dimension vs number of columns |
| 2 | `pca-idea` | PCA: directions of greatest variance | first component follows the spread; centring; a component is a mix, not one column | variance along a direction; components are uncorrelated; at most as many components as features | PCA line vs regression line; forgetting to centre; one outlier swings PC1 | near-equal variances make directions unstable |
| 3 | `pca-maths` | PCA by eigenvectors and by SVD | covariance diagonal = variances; what an eigenvector is; eigenvalue = variance along the component | eigenvalue order from a solver; share of variance from eigenvalues | SVD of X gives the same answer; singular values vs eigenvalues; why SVD; fewer rows than features | X^T X loses a direction in floats; arbitrary sign of a component |
| 4 | `explained-variance` | Explained variance and choosing the number of components | ratio = variance / total; ratios add to 1; decreasing order | cumulative ratio and a threshold; scree plot elbow; total variance is preserved | eigenvalue below 1 on standardised data; choosing k by cross-validation | training explained variance inflated when rows are few; ratios not comparable across scalings |
| 5 | `scaling` | Scaling before PCA | units change variance; standardised features each bring variance 1 | unscaled vs standardised first component; shifts do not matter | standardised PCA = correlation matrix; when not to standardise (same-unit pixels) | rare one-hot flags after standardising; same unit but standardise anyway (shared movement) |
| 6 | `reconstruction` | Reconstruction and what is lost | transform then inverse transform; lossy like a JPEG; all components = exact | reconstruction error = dropped spread; what must be stored; new rows use the training mean | error as an anomaly score; why dropping components denoises; training error always falls with k | on-subspace anomalies are missed; denoising erases rare patterns |
| 7 | `lda` | LDA: a supervised projection | uses labels; classes - 1 components; far-apart means and tight classes | the between/within ratio; output shape; projection and classifier in one; PCA vs LDA on banded classes | limit is min(classes - 1, features); why classes - 1; equal means defeat LDA | more features than rows (singular scatter, shrinkage) |
| 8 | `tsne-umap` | t-SNE and UMAP for pictures | a 2-D map of neighbours; axes have no meaning; no labels used | gaps between clusters; cluster sizes; no transform for new rows; perplexity | perplexity must be below the row count; UMAP maps new rows; compare several seeds | t-SNE coordinates as model features; clumps invented from noise |
| 9 | `selection` | Feature selection vs feature extraction | keep columns vs build columns; dropping a constant column; kept columns keep their meaning | filter, wrapper, embedded; a univariate filter in code; interpretability | features useful only together (XOR); PCA still needs every input | selecting before cross-validation; unstable choice between correlated features |
| 10 | `other-methods` | Other methods and how to choose | PCA is linear (a ring); what an autoencoder's code is | a circle gives equal ratios; centring destroys sparsity (truncated SVD) | an added squared-radius column lets PCA split rings (the kernel idea); its rows x rows cost; linear kernel = PCA | linear autoencoder = PCA subspace; PCA before a deep autoencoder |

## Must-know facts
- The dimension of a dataset is its number of feature columns. Cells of feature space multiply with every added feature, so a fixed number of rows covers less and less of it.
- In high dimensions the nearest and farthest neighbours are almost equally far, and noise features dominate distances. What matters is the intrinsic dimension of the data, not the column count.
- PCA centres the data, then finds orthogonal directions of greatest variance. Scores are projections on those directions and are uncorrelated.
- A principal component is a weighted mix of all original columns. PCA never uses labels.
- The first component minimises squared perpendicular distance to a line; regression minimises vertical distance.
- The components are the eigenvectors of the covariance matrix; each eigenvalue is the variance along its component.
- Libraries use an SVD of the centred data: components are the right singular vectors, variances are S^2 / (n - 1). Forming X^T X squares the condition number.
- With n rows there are at most n - 1 components with non-zero variance. The sign of a component is arbitrary.
- Explained variance ratio = component variance / total variance. Ratios are in decreasing order and add up to 1; rotation preserves total variance.
- Choose k by a cumulative threshold or a scree elbow as a start, and by cross-validation when PCA feeds a model.
- Variance depends on units: multiply a feature by c and its variance is multiplied by c^2. Standardise features with different units; PCA on standardised data is PCA on the correlation matrix. Shifts do not matter.
- Reconstruction = inverse transform. The error is the spread in the dropped components. It is zero with all components kept and always falls on the training rows as k grows.
- Fit PCA on training rows only; new rows are centred with the training mean.
- LDA is supervised: it maximises between-class over within-class scatter and gives at most min(classes - 1, features) components.
- t-SNE and UMAP preserve neighbourhoods. Distances between clusters, cluster sizes and axes are not meaningful. t-SNE has no transform for new rows; perplexity must be below the number of rows.
- Feature selection keeps original columns (filter, wrapper, embedded); extraction builds new ones. Selection keeps interpretability and lets you stop collecting dropped features.
- Any step that learns from data (scaler, PCA, selector, LDA) belongs inside the cross-validation pipeline.
- PCA is linear. Kernel PCA handles curves at the cost of a rows x rows matrix; truncated SVD skips centring and so suits sparse data; an autoencoder is a non-linear, data-hungry generalisation, and a linear one learns the PCA subspace.

## Common traps (each one must have at least one question)
- "Reduction only removes information, so it can only hurt" / "fewer dimensions is always better" -> it helps when the removed part is noise; it must be measured.
- "4,096 columns means the curse of dimensionality" -> the intrinsic dimension decides.
- "The first component is the highest-variance original column" -> it is a mix of all columns.
- Reading PC1 as a regression line -> PCA minimises perpendicular distance and has no target.
- Running an SVD on data that was not centred -> the first direction points at the mean.
- One outlier in the data -> the first component swings towards it.
- Interpreting components whose variances are nearly equal -> their directions are arbitrary.
- Taking the first column of `eigh` -> eigenvalues come smallest first.
- Building X^T X for nearly duplicate columns -> a direction is lost to float rounding.
- A rule that depends on the sign of a PCA score -> v and -v are both valid.
- Expecting 20 components from 5 rows -> at most n - 1 carry variance.
- "95% explained variance on the training rows" with few rows and many features -> pure noise reaches 100%.
- Comparing explained variance between raw and standardised data -> different totals.
- Skipping scaling with mixed units -> the large-unit column becomes the first component.
- Standardising same-unit pixels or rare one-hot flags -> near-constant columns are blown up.
- "Kelvin vs Celsius changes PCA" -> shifts are removed by centring; only stretching matters.
- Forgetting that compression must also store the components and the mean.
- Centring new rows with their own mean -> they must use the training mean.
- Choosing k by lowest training reconstruction error -> it always picks the largest k.
- Reconstruction error as the only anomaly score -> an extreme point on the subspace scores 0.
- PCA denoising before detecting rare events -> rare patterns sit in the dropped components.
- "LDA gives as many components as features" -> at most min(classes - 1, features).
- LDA on classes with the same mean -> nothing to separate.
- LDA with more features than rows -> singular within-class scatter; use shrinkage or PCA first.
- Reading distance between t-SNE clusters, or their size -> not meaningful.
- Default perplexity on a tiny dataset -> ValueError; perplexity must be below the row count.
- Believing one t-SNE run -> compare seeds and perplexities; noise can form clumps.
- t-SNE coordinates as model features -> no transform for new rows, and the test rows shaped the map.
- A univariate filter on features that only work together -> both are dropped.
- "PCA to 5 components means we can remove 75 sensors" -> every component needs all inputs.
- Selecting features on all rows before cross-validation -> noise scores 0.9.
- "The dropped one of two correlated features does not matter" -> the pair is interchangeable.
- Centring a sparse matrix -> it becomes dense; use truncated SVD.
- Kernel PCA on millions of rows -> the kernel matrix is rows x rows.
- "A linear autoencoder beats PCA" -> it learns the same subspace.

## Interview angle
- **"Explain PCA to a non-specialist, then to an engineer."** It turns the axes so that the first few point along the directions where the data varies most, then keeps only those. For the engineer: centre the data, take the SVD (or the eigenvectors of the covariance matrix), sort by variance, project on the top k. The components are orthogonal, the scores uncorrelated, and each eigenvalue is the variance kept.
- **"How do you choose the number of components?"** Start from the cumulative explained variance (90 to 95%) or the scree elbow. If PCA feeds a model, treat k as a hyperparameter and cross-validate the whole pipeline. Never judge by training reconstruction error, and remember that explained variance is not accuracy.
- **"Do you scale before PCA?"** Yes when the features have different units, because variance depends on the unit and the largest numbers would win. Not automatically when all features share a unit and their spread is meaningful, and with care for rare binary flags.
- **"PCA vs LDA vs t-SNE?"** PCA: unsupervised, linear, reusable mapping, good default for features and compression. LDA: supervised, at most classes - 1 axes, best when class means differ. t-SNE/UMAP: non-linear pictures of neighbourhoods; do not read distances, sizes or axes, and do not use t-SNE output as model features.
- **"Feature selection or PCA?"** Selection when the original columns must stay explainable or when dropped features should no longer be collected; PCA when features are many, correlated and their individual meaning does not matter. Either way the step is fitted on training folds only.

## Source material
To be added.
