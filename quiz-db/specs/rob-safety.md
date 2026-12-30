# Demonstration, People & Safety: coverage spec

**Ladder:** Specialist Topics › AI for Robotics   ·   **Prerequisites:** ml-types (supervised and reinforcement learning), basic probability (multiplying chances), Python basics (lists, dicts, functions)
**Why it matters for AI/ML:** A model that is wrong on a screen shows a wrong word; a model that is wrong in a robot moves mass near people. This subject teaches how robots learn from people, why copying drifts, how an instruction becomes an action that has been checked, and how to reason with numbers about stopping, safe states, testing and trust.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `imitation` | Learning by imitation | copying as supervised learning; no reward needed; nearest example | a cue that was never recorded; no examples of recovery; replay against an offset to the object | learning a sign that follows the action; repeating the last action scores well | errors that fall on the moment that decides the task |
| 2 | `compounding` | Compounding error and asking the expert | what compounding is; drift by hand | steps lost after the first mistake; growth step by step; labels for states the robot reached | shifted cameras as recovery examples; two rounds of asking | cost grows with the square of the length; frames before a takeover |
| 3 | `teaching` | Ways of teaching and uneven demonstrations | guiding by hand; remote control from a safe place; scaled motion | from a human hand to a gripper; the average of left and right; filtering demonstrations | pauses that are copied; the teacher in the picture | delay between image and action |
| 4 | `preferences` | Learning what people want | why a goal travels further than a motion; scoring two routes | what a push means; a trade-off read from one choice; several rewards fit one demonstration | weights that fit all choices; people who choose imperfectly | features that no demonstration has shown |
| 5 | `instructions` | From an instruction to safe actions | possible, allowed, understood; understood is not safe | proposals checked against the map; useful times possible | order of steps; checks during the action; a spoken stop is not enough; check and retry | steps that are safe alone and unsafe together |
| 6 | `near-people` | Working near people | parts of the stopping distance; how far a person gets; trapping | stopping distance; speed doubled; slowing with distance; sharp tools | the gap with both sides moving; peak force at contact | speed at a blind corner; protective stops that people bypass, and why the layout invites it |
| 7 | `handover` | Reading intent and handing over an object | handles first; when to let go | release by load; avoiding the part a person reaches for; wrong predictions per day | belief about the goal; first touch is not a grip; motion that shows its goal | what a prediction may and may not decide |
| 8 | `safe-states` | Failure modes and safe states | what a safe state is; motors off in the air; an arm without brakes | brakes that close without power; a missing signal; restarting on purpose | battery for the way home; a car that loses a sensor | shared causes of failure; a gripper without power |
| 9 | `testing` | Simulation, staged trials and rare failures | order of the test stages; what a simulation does not show | clean trials by hand; three divided by n; near misses | 20 clean trials; how many trials are needed; trials that are all alike | one failure in the count; trials of an older version; from a test case to a rate per km |
| 10 | `trust` | Logs, privacy, responsibility and trust | why logs exist; what a camera sees; too much trust | keeping only the last moments; images that need not be stored; false alarms; tasks and jobs | clocks that disagree; blame without control; reliability by kind of item; pace of work | skills that fade; evidence against privacy |

## Must-know facts
- Behaviour cloning is supervised learning: observation in, expert's action out. No reward is needed.
- A copy can only use what was recorded. A cue the expert felt, smelled or knew is missing.
- A small mistake leads to states the expert never showed, where the next mistake is more likely. If a robot stays lost after its first mistake, the expected cost grows roughly with the square of the run length while mistakes are rare.
- The repair is data from states the robot itself reaches, labelled with what the expert would do there.
- Two good ways past an obstacle can average to a bad one.
- Demonstrations usually fit several rewards. They say nothing about features that never varied.
- Before acting on an instruction: is it understood, possible and allowed? Repeat the check while acting.
- Stopping distance = speed × reaction time + speed² / (2 × deceleration). Twice the speed means four times the braking part.
- The person moves too. The gap must cover the person's motion during the whole stopping time.
- A force limit that suits a blunt surface does not make a blade safe: the same force acts on a tiny area.
- Let go of an object when the other side carries it, not when it is touched.
- "Stop" has no single meaning: an arm must hold its load, a drone must land, a car must leave the traffic.
- Two sensors that share a power supply are not two independent sensors.
- After n independent trials without failure, the failure rate is below about 3/n with 95% confidence, for the conditions and the version that were tested.
- Trust should match the measured reliability for the task at hand, neither above it nor below it.

## Common traps (each one must have at least one question)
- Judging a copy by its score on recorded frames -> it may fail at the few moments that matter.
- Adding more perfect demonstrations against drift -> still no example of coming back.
- Averaging uneven demonstrations -> a path that nobody showed.
- Training on the robot's own actions before a takeover -> the mistake is taught.
- Reading a push as one moved point instead of a preference.
- Checking only at the start of an action.
- Forgetting the reaction time, or the person's own movement.
- Releasing at the first touch.
- Cutting the power and calling it safe.
- Multiplying failure chances that share a cause.
- "It worked 20 times, so it is safe."
- Counting trials of an earlier version.
- Naming a person as responsible who has no time to act.
- Showing one average reliability for easy and hard work.

## Interview angle
- **"Your cloned policy looks perfect offline and fails on the robot. Why?"** Offline frames come from the expert's states. The robot drifts into others, and a few decisive moments weigh little in the average. Run it in closed loop, collect labels where it goes wrong, check for cues that leak the action.
- **"How do you let a language model control a robot?"** It proposes steps from a list of tested skills. Ordinary code checks each step against the map, the state and the limits, before and during the action. The stop does not depend on the model.
- **"How fast may the robot drive here?"** Work back from the visible distance: reaction, braking, and the person's own movement in that time.
- **"We had 500 clean runs. Can we launch?"** If the runs were independent, that supports a rate below about 0.6% at 95% confidence, for these conditions and this version. Compare it with the harm of a failure and the number of runs per day.
- **"What should the robot do when something breaks?"** Go to the state that is safe for this machine and this moment, reached without the broken part, and wait for a person.

## Source material
To be added.
