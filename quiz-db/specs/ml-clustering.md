# Clustering & Anomaly Detection: coverage spec

**Ladder:** Stage 1 · ML Fundamentals › Algorithms in Depth   ·   **Prerequisites:** ml-types (supervised vs unsupervised), ml-models (k-means at overview level), NumPy basics, mean and standard deviation
**Why it matters for AI/ML:** Most real data has no labels. Clustering is how you find customer segments, group support tickets or embeddings, and get a first look at a new dataset; anomaly detection is how you find fraud, faults and bad data without labelled examples. Both are easy to run and easy to misread, so the skill is knowing what each method assumes, how it fails and what its output does not prove.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `purpose` | What clustering is for and what it cannot tell you | output is a group number per row; people name the groups; different features give different groupings | profiling clusters; a cluster is not a target; a hard label hides a close call | clustering vs classification when labels exist | testing cluster differences on the features that built them (double dipping) |
| 2 | `distance-scaling` | Distance and scaling | Euclidean and Manhattan distance on tiny points | z-scores; cosine vs Euclidean | when not to standardise; min-max and one outlier; distances in high dimensions | many irrelevant features drown the useful ones |
| 3 | `kmeans-steps` | k-means step by step and its objective | assign to nearest centre; update to the mean; inertia by hand | run the loop to convergence by hand | why the mean (and the median for Manhattan) | why the loop must stop; why that is not the best answer |
| 4 | `choosing-k` | Choosing k | k is chosen by you; reading the drops in inertia; k = n gives 0 | why inertia must fall with k; silhouette of one point; negative silhouette | silhouette merging nearby groups; no elbow; silhouette needs k >= 2 | held-out inertia does not fix the problem |
| 5 | `init-failures` | Initialisation and failure shapes | a mean is pulled by an outlier | k-means++ idea; long stripes cut the wrong way; comparing restarts | a stuck start by numbers; unequal sizes; an outlier takes a cluster; chance of a good random start as k grows | fixing the outlier, not the start; restarts cannot fix a wrong objective |
| 6 | `hierarchical` | Hierarchical clustering and linkage | merge the closest pair; n - 1 merges; one tree, many cuts | single, complete, average distance; reading and cutting a dendrogram | chaining; single vs complete on a chain; Ward; n squared cost | greedy merges cannot be undone; single linkage and DBSCAN |
| 7 | `dbscan` | DBSCAN and density | eps, min_samples, counting neighbours; no k needed | core, border, noise; effect of eps | counting the three kinds; k-distance plot | one eps cannot fit two densities; high dimensions; order-dependent border points |
| 8 | `gmm-em` | Gaussian mixtures and EM | soft assignment as probabilities that add up to 1 | E-step and M-step by hand; covariance shapes | relation to k-means; unequal sizes; parameter count; BIC | collapsing component; a bad start inherited from k-means |
| 9 | `evaluation` | Evaluating clusters without and with labels | internal vs external checks | Rand index by pairs; why "adjusted" | stability across seeds; a score shares the method's distance | silhouette prefers round clusters; low ARI against one labelling |
| 10 | `anomaly` | Anomaly detection | score then threshold; flag-nothing accuracy | isolation forest idea; k-nearest-neighbour score; precision of flags; contamination is a choice | local density; base rates; isolation depth | training data that contains the anomalies; evaluating with an alert budget |

## Must-know facts
- Clustering returns a group number per row. The numbers carry no meaning and no order; a person reads the rows and names the groups.
- There is no single correct clustering. The features, the scaling, the distance and the algorithm all change the answer, so choose them for the decision at hand.
- Distance-based methods treat every feature unit as equal. Standardise features measured in different units; leave features that already share a unit (map coordinates) alone.
- k-means repeats two steps: assign each point to its nearest centre, then move each centre to the mean of its points. Each step can only lower inertia, so it stops, but at a local optimum.
- Inertia is the sum of squared distances from points to their own centre. It falls whenever k grows and is 0 at k = n, so the lowest inertia cannot choose k.
- Silhouette of a point is (b - a) / max(a, b): a is the mean distance to its own cluster, b to the nearest other cluster. Near 1 is good, near 0 is on a border, negative is probably misplaced.
- k-means++ picks starting centres far apart; restarts keep the run with the lowest inertia. Both reduce bad local optima, neither removes the shape assumptions.
- k-means expects round clusters of similar size and spread. It cuts long, unequal or curved groups and lets outliers pull or steal a centre.
- Agglomerative clustering merges the two closest clusters n - 1 times. Linkage defines "closest": single = nearest pair, complete = farthest pair, average = mean of all pairs, Ward = smallest rise in within-cluster squared distance.
- A dendrogram's height is the distance at which two clusters merged; a horizontal cut gives one clustering, and you can choose the cut after the run.
- DBSCAN: a core point has at least min_samples points within eps (itself included); a border point is within eps of a core point; the rest is noise. It finds any shape and needs no k, but one eps fits one density.
- A Gaussian mixture gives each point a probability for each component. EM alternates the E-step (compute those probabilities) and the M-step (recompute weights, means and covariances from them).
- k-means is the limit of a Gaussian mixture with equal round components and hard assignments.
- Without labels use internal checks (silhouette) and stability; with labels use the adjusted Rand index, which ignores cluster names and is about 0 for a random grouping.
- An anomaly detector produces a score; the threshold (or contamination) is your decision. With rare anomalies accuracy is useless: use precision and recall of the flags.

## Common traps (each one must have at least one question)
- "The algorithm found 4 clusters, so there are 4 kinds of customer" -> it returns what you asked for; another feature set gives another answer.
- Asking which cluster "is" the churners -> clusters describe similarity, not a target you never gave.
- Clustering when labelled groups already exist -> use a classifier.
- Testing whether clusters differ on the features used to build them -> they were built to differ; the test proves nothing.
- Leaving rupees and years unscaled -> the big-number feature decides everything.
- Standardising map coordinates -> stretches the map.
- Min-max scaling with one outlier -> the normal values are squeezed together.
- Adding every available column -> irrelevant features drown the useful ones.
- "k-means converged, so this is the best clustering" -> converged means stuck, possibly at a bad local optimum.
- Choosing k by the lowest inertia, or by held-out inertia -> both keep falling (held-out inertia with small bumps at most), so a large k wins.
- Treating the best silhouette as the true k -> it can merge two nearby groups, and it cannot say "one group".
- Comparing inertia across different k to pick a winner -> only runs with the same k are comparable.
- Trusting k-means on stripes, unequal sizes or data with outliers -> it cuts the long group, splits the big group, or spends a cluster on the outlier.
- Single linkage on groups joined by a thin bridge -> chaining merges them.
- Hierarchical clustering on a million rows -> the n squared distance table does not fit.
- One eps for dense and sparse clusters -> the sparse one becomes noise or the dense ones merge.
- DBSCAN on many dimensions -> distances bunch up and no eps works.
- Reading a soft assignment of 0.5/0.5 as an error -> it is the model saying the point is between groups.
- A full covariance per component on wide data -> more parameters than the data can support.
- "A mixture model fixes shapes automatically" -> EM also has local optima and often starts from k-means.
- Reading a plain Rand index of 0.4 as partial success -> much of it is chance agreement; report the adjusted index.
- Reading a low ARI against one labelling as a failed clustering -> the labels are one grouping among several valid ones.
- Adding restarts to fix a wrong shape -> restarts find a lower inertia, and the lowest-inertia answer is the wrong one.
- A high silhouette as proof -> it favours round clusters and can prefer the wrong answer.
- "contamination=0.05 found 5% anomalies" -> you told it to flag 5%.
- 99.9% accuracy on a detector -> flagging nothing gets the same.
- Training a detector on data full of the thing you want to catch -> it learns that as normal.

## Interview angle
- **"Walk me through k-means and where it fails."** Pick k starting centres; assign each point to the nearest; move each centre to the mean of its points; repeat until nothing changes. It minimises the within-cluster sum of squares but only to a local optimum, so use k-means++ and restarts. It assumes round, similar-sized clusters and is sensitive to scale and outliers.
- **"How do you choose k?"** Not by the lowest inertia, which always falls. Look at the elbow, the silhouette, stability across seeds and samples, and above all whether the groups are usable for the decision. Say plainly that there may be no single right k.
- **"k-means, hierarchical, DBSCAN or a mixture?"** k-means for many rows and round groups; hierarchical for small data where you want the whole tree; DBSCAN for odd shapes with noise and one density; a mixture when you need probabilities or elliptical groups.
- **"How do you know a clustering is any good with no labels?"** Internal scores are hints. Check that the grouping survives a different seed and a subsample, profile each cluster, and test whether acting on the groups helps.
- **"Design an anomaly detector for payments."** Score each transaction (isolation forest or a density score), set the threshold from the review budget, measure precision and recall on the few confirmed cases, and feed analyst decisions back as labels for a supervised model.

## Source material
To be added.
