# Localisation & Mapping: coverage spec

**Ladder:** Specialist Topics › AI for Robotics   ·   **Prerequisites:** averages, variance, basic probability, Python basics (lists, loops)
**Why it matters for AI/ML:** A robot that does not know where it is cannot use a map, follow a plan or avoid a staircase. Localisation is the clearest working example of reasoning under uncertainty: a belief is moved, blurred, compared with evidence and moved again, many times a second. The same predict-and-update loop is used in tracking, navigation apps and sensor fusion.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `drift` | Dead reckoning and drift | why the error grows; a small error on every step; a constant heading error | sideways error from distance and angle; distance error against heading error; an early turn error against a late one | a heading error that itself grows; an error that differs on every drive | what a compass does and does not fix |
| 2 | `belief` | Belief: a probability for every place | reading a belief; no idea at all; acting on an unlikely but dangerous place | the average of two peaks; a sharp belief can be wrong | most likely room against most likely wing; how cells multiply when the grid gets finer | a belief that is surer than it is right |
| 3 | `grid-filter` | Predict and update on a grid | which cells gain; one update by hand; moving blindly loses certainty | one predict step by hand; two unreliable steps; what each step does; a sequence of doors | evidence against a strong belief; all products are zero | parked robot, near-copies of one scan; steps in the wrong order |
| 4 | `kalman` | The Kalman filter in one dimension | what the gain means; one correction by hand; the gain from its effect | gain and variance by hand; one full cycle; noisier sensor, smaller gain; a jittery estimate | gain while standing still; motion noise set to zero; surprise does not change the variance | where the gain settles; which faults leave a lasting difference and which stay hidden |
| 5 | `particles` | Particle filters | what a particle is; the share of particles in a room | weighted average; resampling with given draws; expected copies; weights after resampling | why copies need noise; effective number of particles | losing a possibility by chance; a sensor too precise for the particles |
| 6 | `landmarks` | Landmarks and matching | what makes a good landmark; position from one distance on a line; one distance on a floor is not enough | two distances; nearest match; spacing as a fingerprint | a gate that depends on the spread; look-alikes closer than the uncertainty | locked out after a wrong match; landmarks in nearly one direction |
| 7 | `occupancy` | Occupancy grids | unknown is not free; counting cells; nothing learned behind a wall | what one beam writes; adding evidence for one cell; driving into unknown cells | cells too large for a doorway; a cap on the evidence; cells treated as independent | glass walls |
| 8 | `slam` | Mapping while localising | what SLAM does; a wall drawn from a wrong position; a perfect laser does not make up for a wrong heading | right shape, wrong place; what the map is relative to; double walls | why old landmarks improve; growth of the joint state; a corridor without features | keeping the whole path; agreeing with your own map |
| 9 | `loop-closure` | Loop closure | what it is; the size of the gap | sharing out the correction; the whole loop is corrected; harm of a false one | a false closure in numbers; checks before accepting; rare true loops | squared errors and one false link; goals stored as coordinates |
| 10 | `recovery` | Kidnapping, recovery and choosing a method | the kidnapped robot; localisation alone or mapping too; known start is easier | noticing that you are lost; why random particles help; one bell curve, two places; a job for a Kalman filter | a small share spread everywhere; a job for a particle filter | a hall that changes daily; average error against getting lost |

## Must-know facts
- Dead reckoning adds up the robot's own motion. Nothing outside corrects it, so errors pile up.
- A constant heading error of a radians gives a sideways error of about distance x a for small a. If the heading error itself grows, the sideways error grows faster than the distance.
- A belief gives every place a probability; the probabilities add up to 1. It can have several peaks, and its average can be a place where the robot surely is not.
- Predict (motion) shifts and spreads the belief. Update (sensing) multiplies each place by how likely the reading is there, then rescales to a total of 1.
- A likelihood of exactly 0 deletes a place. Real sensors fail sometimes, so models keep a small chance for that.
- One-dimensional Kalman filter. Predict: x = x + move, P = P + Q. Update: K = P / (P + R), x = x + K (z - x), P = (1 - K) P.
- A fault in the motion model leaves readings on one side of the prediction. A fixed sensor offset does not: the estimate takes it over, and the difference goes back to 0.
- A gain near 0 trusts the prediction; a gain near 1 trusts the reading.
- In the standard linear filter the variance depends on the noise settings, not on the readings.
- A particle is one full guess of the robot's position and heading. Weight by the reading, resample in proportion to weight, move with noise.
- Resampling only copies. It cannot create a guess where no particle is.
- Landmarks help only when matched to the right entry in the map. A wrong match makes the filter confident and wrong.
- Occupancy grid: a beam is evidence for free along its way, for occupied at its end, and says nothing beyond.
- SLAM: the map needs the position and the position needs the map, so their errors are linked.
- Loop closure corrects the whole loop. A false one bends the map, so it must be checked first.
- Kidnapped robot: confident and wrong. Recovery needs a sign of poor fit and some belief spread over other places.

## Common traps (each one must have at least one question)
- "A tiny heading error is harmless" -> it grows with distance.
- Reporting the average of a two-peaked belief.
- Forgetting to rescale after an update.
- Expecting every move order to succeed exactly.
- Giving a reading the probability zero -> every product can become zero.
- Counting near-copies of one scan as fresh evidence.
- Setting the motion noise of a Kalman filter to zero -> it stops listening.
- Reading a large gain as trust in the prediction.
- Expecting equal weights to keep two groups of particles equal.
- Using very few particles with a very precise sensor.
- Matching to the nearest look-alike when the uncertainty is larger than their spacing.
- Treating unknown cells as free.
- Judging a map by how well the robot agrees with it.
- Accepting a loop closure because two places look alike.
- Choosing by average error alone and ignoring how often the robot gets lost.

## Interview angle
- **"Why not just count wheel turns?"** Every small error stays in the sum. Heading errors are the worst, since each later metre is driven in the wrong direction. Something outside the robot must correct it.
- **"Explain a Bayes filter in one minute."** Keep a probability for every place. When the robot moves, shift and blur it. When it senses, multiply by how well each place explains the reading and rescale. Repeat.
- **"Kalman filter or particle filter?"** Known start, one peak, roughly linear motion and sensing, small computer: Kalman type. Several possible places, unknown start, odd-shaped uncertainty: particles, at a higher cost.
- **"Why is SLAM harder than localisation?"** There is no trusted map to compare with. Errors in the path go into the map and come back. Loop closures break the circle, and false ones do great harm.
- **"Your robot is confidently in the wrong place. What now?"** Watch how well readings fit. When the fit stays poor, spread some belief over the whole map and let the readings decide.

## Source material
To be added.
