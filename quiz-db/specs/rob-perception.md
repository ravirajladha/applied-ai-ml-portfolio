# Sensors & Perception: coverage spec

**Ladder:** Specialist Topics › AI for Robotics   ·   **Prerequisites:** Python basics (lists, loops), averages and the median, simple fractions, the idea of standard deviation
**Why it matters for AI/ML:** A robot acts on readings, not on the world. Every reading has a range, some noise, an age and a way of being wrong, and a model fed with it inherits all four. Most "the model failed" stories in robotics start with a sensor that was miscalibrated, late or blind.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `measuring` | What sensors measure: range, resolution and rate | encoder, gyroscope, force sensor and contact switch; turning rate times time | a reading at the end of the range; rounding to the resolution; distance driven between readings; fine steps are not accuracy | a wheel that seems to turn backwards; what an accelerometer reads at rest | force from motor current behind a gearbox; play between motor and joint |
| 2 | `noise` | Noise, bias and drift | telling bias from noise; averaging leaves a bias | a small gyroscope bias adds up; noise falls with the square root of n; warming up | total error when bias remains | when bias overtakes noise in an integrated angle; repeated readings are not new readings |
| 3 | `calibration` | Calibration | comparing with a known value; subtracting the zero reading | two-point calibration; offset against scale; calibration does not remove scatter | fitting a line; turning the sensor over; a rotated mount shows with distance | judging three fits by the noise, and testing beyond the fitted range |
| 4 | `odometry` | Wheel odometry and slip | ticks to distance; a spinning wheel still counts | wheel radius and pi; running counters; wrong wheel size | counter overflow; speed steps at low speed; there-and-back hides a scale error | errors that cancel on a one-way square |
| 5 | `ranging` | Lidar and ultrasound | why the time is halved; echo to distance; soft surfaces | light by hand; glass; dark surfaces; a scan in one plane | gaps between beams; sound in cold air | an echo of the previous ping; points floating at an edge |
| 6 | `cameras` | Cameras, projection and stereo depth | one image gives direction, not distance; size in pixels; twice as far, half the height | projecting a point; depth from disparity; motion blur in the dark | depth error grows with distance; blank walls; the baseline trade-off | a leaning pole and rows read in turn; distance from the floor line |
| 7 | `filtering` | Averages, medians and low-pass filters | mean against median with one wild value; smoother means later | a step through a moving average; the low-pass update; median keeps a step | delay turned into centimetres; two glitches in a row; a loop that swings | median before low-pass; averaging angles |
| 8 | `fusion` | Fusing two sensors | trust the steadier sensor more, not only; a weighted mean | weights from variances; the fused variance; gyroscope with accelerometer | weighting by standard deviation; a steady sensor with a bias | an error both sensors share; what bias remains in a complementary filter |
| 9 | `timing` | Time stamps and late readings | what a stamp means; disagreement through age | matching by nearest stamp; reading between two stamps | errors that appear only while turning; delay from an angle; a scan taken while moving; finding the delay between two signals | a reading that arrives late |
| 10 | `failures` | Perception that fails, and noticing it | a frozen reading; silence is not "clear" | impossible jumps; stale data; three sensors can vote | adding up small residuals; confident in an unfamiliar scene; one cause blinds two sensors | false alarms per hour; fusion that hides a dead sensor |

## Must-know facts
- An encoder measures an angle, a gyroscope a turning rate, an accelerometer the push on it (about 9.8 m/s² upwards when at rest), a force sensor how hard, a contact switch only whether.
- Range = the smallest and largest value a sensor can report. Resolution = its smallest step. Rate = readings per second. None of them says how close to the truth a reading is.
- Noise scatters from reading to reading; bias is a constant offset; drift is an offset that changes slowly. Averaging reduces independent noise and leaves bias.
- The noise of a mean of n independent readings is the noise of one divided by the square root of n.
- Adding up a turning rate also adds up its bias: 0.1 degrees per second becomes 6 degrees in a minute.
- Calibration compares with known values and corrects offset and scale. One reference point cannot separate the two.
- Distance from ticks = ticks / ticks per turn × 2 × pi × wheel radius. Slip breaks it without any sign in the ticks.
- Time of flight: distance = speed × time / 2, because the pulse goes there and back.
- Lidar has trouble with glass, mirrors and dark surfaces; ultrasound with soft or slanted ones; both with things thinner than their spacing or outside their plane.
- Pinhole: size in pixels = focal length in pixels × real size / distance. One image fixes a direction, not a distance.
- Stereo: depth = focal length in pixels × baseline / disparity. The error for one pixel grows with the square of the depth.
- A moving average of n readings lags a steady ramp by (n − 1) / 2 readings. All causal smoothing costs delay.
- A median ignores a glitch if it fills less than half the window.
- Independent, unbiased readings: weight by 1 / variance; fused variance = 1 / (1/v1 + 1/v2), smaller than either.
- A stamp should say when the reading was taken, not when it arrived.
- No reading is not the same as nothing there.

## Common traps (each one must have at least one question)
- "More digits, so more accurate" -> resolution is not accuracy.
- Reading the maximum range as an object at that distance.
- Averaging longer to remove a bias.
- Counting repeated copies of one reading as independent readings.
- Correcting an offset at one point and calling the sensor calibrated.
- Using a calibration curve outside the range it was fitted on.
- Taking the wheel's diameter for its radius; adding running counts.
- Trusting odometry because a there-and-back drive ends at zero.
- Forgetting to halve the echo time.
- Sending the next ping before the last echo is back.
- "Lidar sees it because I see it."
- Doubling the distance and expecting a quarter of the height.
- Averaging a wild value in instead of taking the median; smoothing before removing it.
- Averaging 359 and 1 degrees to 180.
- Weighting by standard deviation instead of variance; weighting a biased sensor by its small scatter.
- Treating two sensors with a shared error as independent.
- Applying a late reading to where the robot is now.
- Taking silence, or high confidence, as proof that the path is clear.
- Two copies of one sensor as protection against one cause.

## Interview angle
- **"Your robot thinks it is 30 cm away from where it is. How do you debug it?"** Look at when the error appears. Constant: offset. Grows with distance: scale or a rotated mount. Grows with time at rest: drift. Only while turning: time stamps. Suddenly: slip or a bad match.
- **"Lidar or camera?"** Lidar gives distance directly and works in the dark, but has trouble with glass and dark surfaces and sees little detail. A camera gives rich detail and depends on light, and its depth is indirect. They fail differently, which is the reason to use both.
- **"How do you combine two sensors?"** Remove bias first, match the times, weight by one over the variance, and reject readings that disagree far beyond the expected noise.
- **"Why not just filter harder?"** Delay. The robot acts on where things were, and a control loop can start to swing.
- **"How does a robot know its perception has failed?"** Checks that do not rely on the same sensor: age, frozen values, impossible jumps, disagreement with another sensor, input unlike the training data. Then a safe reaction.

## Source material
To be added.
