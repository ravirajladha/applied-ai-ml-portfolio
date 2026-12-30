# Learning to Act: coverage spec

**Ladder:** Specialist Topics › AI for Robotics   ·   **Prerequisites:** Python basics (dicts, lists, loops), averages, simple chances, the idea of a learning rate
**Why it matters for AI/ML:** Some skills are hard to write down as rules and have no answer key: walking on rubble, grasping an unknown object. A robot can learn them from rewards. The arithmetic is small; the hard parts are the reward, the number of tries, the difference between simulator and world, and the damage done on the way. Knowing when not to learn is part of the skill.

## Topics

| # | Topic slug | Topic | Amateur | Intermediate | Advanced | Expert |
|---|-----------|-------|---------|--------------|----------|--------|
| 1 | `episodes` | States, actions, rewards and episodes | telling state, action and reward apart; what an episode is; counting steps of experience | following a small world step by step; a state that lacks the speed; the same action with different outcomes | an episode cut by a time limit; tables that explode with the number of joints; two places that look alike | commands that act late: which of them belong in the state |
| 2 | `returns` | Returns and discounting | adding up rewards; discounting one later reward | working backwards through the rewards; how the discount changes a choice; a steady reward for ever | the discount is per step, not per second; adding a constant to every reward | cutting the sum and guessing the rest; a discount too low for a long task |
| 3 | `values` | The value of a state and of a policy | value as expected return; working back from the end; it depends on the policy | an average over chances; choosing by reward plus next value | a state that can repeat; sweeps that carry news one step at a time; state values need a model to act on; two states that feed each other | improving a policy in one state, given exact values |
| 4 | `exploring` | Exploring against exploiting | which act explores; one try is not enough; an exploration rate on fixed draws | hopeful starting values; why exploring is reduced over time | jitter that goes nowhere; a bonus for rarely tried actions; the price of exploring | rewards that random actions almost never reach |
| 5 | `q-learning` | Q-learning updates by hand | what an entry means; an update at the end of an episode; reading the best action | a full update; learning rate of 1; a target below the old value | how a reward travels back through a chain; learning about the greedy policy while exploring; a fixed rate follows change | a next value added after the last step; the maximum of noisy estimates is too high |
| 6 | `policy-gradients` | Policy gradients in outline | good actions become more likely; one probability up, the others down | comparing with an average return; why the comparison is needed; motor commands from a bell curve | where the noise comes from; two updates followed by hand; the price of less noise | a large bad step spoils the next data; leaving out rewards that came before the action |
| 7 | `rewards` | Designing rewards, and their loopholes | a loophole in a cleaning reward; a loophole is not a program error | paid progress with free retreats; weighing time against collisions; small rewards on the way | a penalty so large that nothing moves; progress bonuses that cancel on a loop | a success signal that can be fooled |
| 8 | `samples` | Sample cost and simulation | why a simulator helps; hours of real tries; resets | many fast copies; using a stored step more than once | long runs inside a learned model; errors that pile up | the step time at which two methods break even |
| 9 | `reality-gap` | The gap to reality | what differs; what randomising the simulator means | training over a range; counting which floors a policy handles; measuring the gap | a range that is too wide; better pictures do not mend physics; fitting the simulator to a measurement | telling a delay from mass or friction by replaying commands; working out hidden properties from recent motion |
| 10 | `safe-or-not` | Exploring safely, and when not to learn | a hard limit on commands; a fallback controller; a simple controller may be enough | why a penalty does not protect; which job needs no learning; limits outside the policy | a fallback with two thresholds; small learned corrections; does the gain repay the training | the limiter and the log disagree; a fallback that takes over too late |

## Must-know facts
- State: what the robot knows about the situation. Action: what it chooses. Reward: a number after the action. Episode: one run from a start to an end.
- A good state holds what is needed to predict what comes next. If speed or pending commands matter, they belong in it.
- Return = sum of the rewards from now on, each multiplied by the discount once per step of waiting. Backwards: return now = reward + discount x return from the next step.
- A constant reward r for ever is worth r / (1 - discount).
- The discount is per step. If the steps become shorter, the same discount looks less far ahead in seconds.
- The value of a state under a policy = the average return from there when following the policy.
- Action value Q(s, a) = the return expected after taking a in s and then acting by the policy (in Q-learning: greedily).
- Q-learning: new = old + rate x (reward + discount x best next value - old). After the last step the next value is 0.
- An episode that is merely cut by a time limit is not an end of the task; the next value still counts.
- Exploring costs reward now and buys knowledge. Exploiting uses what is known.
- Policy gradients raise the chance of actions that were followed by better-than-usual returns and lower the others. Subtracting an average return usually lowers the noise and leaves the average push (almost) unchanged.
- The typical error of an average falls with the square root of the number of episodes: half the error costs four times the data.
- A robot maximises the reward as written. Pay for the result, and check the result by a second signal.
- Many learners need very many tries. Simulation makes tries cheap, parallel, resettable and harmless.
- A policy trained in one exact simulator can depend on its errors. Randomising the simulator within plausible ranges trains for a family of worlds.
- Limits and fallback controllers must hold whatever the policy asks for, so they sit outside it.
- If the motion is well understood and a classic controller meets the need, do not learn.

## Common traps (each one must have at least one question)
- Leaving speed or delay out of the state -> the same state needs different actions.
- Treating a time limit as a real end -> good states look bad.
- Keeping the discount when the control rate goes up -> the robot becomes short-sighted.
- Taking the converged values after one or two sweeps -> news travels one step per sweep.
- One try per action -> a lucky or unlucky first result decides.
- Fresh random commands at a high rate -> they cancel and explore little.
- Forgetting "- old" in the update, or using the next action taken in place of the best.
- Adding a next value after the last step of an episode.
- Pushing up every action because all returns are positive.
- Paying for progress without charging for the way back.
- A huge penalty -> standing still is the best policy.
- "The simulator says 98%" -> only a test on the robot measures the gap.
- Randomising over an absurd range -> a timid policy.
- Trusting a penalty to protect the robot -> it is learned by crashing.
- Logging the command that was asked for and not the one that was carried out.
- Learning what a tuned controller already does well enough.

## Interview angle
- **"Do one Q-learning update."** Compute the target, reward plus discount times the best next value (0 after the end). Move the old value towards it by the learning rate.
- **"Why are policy gradient estimates noisy?"** Each is built from a few sampled episodes, and each return mixes the effect of one action with every other action and with chance. Use more episodes, compare with an average, and count only the rewards after the action.
- **"Works in simulation, fails on the robot. What now?"** Replay the same commands in both and compare the motion, fix what is systematically off (delay, friction, mass), randomise what stays uncertain, then test on the robot under limits.
- **"How would you let a robot explore near things that break?"** Begin in simulation, clip the commands, keep a tested controller that takes over while recovery is still possible, and widen the limits step by step.
- **"Would you use learning here?"** First ask what a classic controller achieves and what is needed. Learn where contact, vision or unknown objects defeat a simple model and where tries are affordable.

## Source material
To be added.
