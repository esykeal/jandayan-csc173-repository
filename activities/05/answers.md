# Ask, Verify, Teach: Deep RL

Pair number: · Partner 1: (Vincee Ezekiel Jandayan, 2023-0284, Deepseek) · Partner 2: (Joaquin Mikel Ermita, 2023-0957, Gemini)

## Warm-up (each partner, before comparing)

Partner 1:

- W1: A reinforcement learning agent learns through trial and error and gives an answer that it thinks is better over time.
- W2: I don't know
- W3: I would rather take a longer (and presumably safer) path rather than walk next to a cliff where (I think) has a higher chance of me entirely ending my existence.

Partner 2:

- W1: I think in reinforcement learning, you get how or why that answer is the right one.
- W2: Probably an exponential value.
- W3: I would both walk next to the cliff and take a path longer through the middle. 10% is very small, so I would probably start through the middle and then walk next to the cliff or bali. I would walk first next to the cliff and then through the middle

## Station A (Partner 1)

**Explore:**

A1: The robot first reached the trophy in episode 7. It reached episode 23 for it to reach trophy for 10 in the last 10 successful times in the trophy. It takes 33 steps to the trophy.

A2: S₀,A₀,R₁,S₁,A₁,R₂,S₂,A₂,R₃,S₃,A₃,R₄,S₄,A₄,R₅,S₅
The total reward is 16.

A3: The discount factor where the agent switches from feast later to snack now is 0.83. The G(snack) and the G(feast) at γ =0.8 are 2.00 and 1.34 respectively. The G(snack) and the G(feast) at γ =0.9 are 2.00 and 3.87 respectively.

**Verify:** (each checkable AI answer, ✅/❌ and why)

✅, The total is _11.511_.

✅, Matches slide 8. A higher γ makes later rewards worth more.

✅, Matches slide 5. The robot kept trying different paths.

**Summary (3 bullets):\***

- Reinforced learning is a feedback loop where the agent interacts with its environment and get rewarded (or not)
- Markov Decision Process (MDP), where the future actions only depend on the present one, the current state.and to maximize the future total reward, Gt
- Discount Factor where 1 represents that you are patient and 0 is where you want the reward now.

**Quiz question for Partner 2** (answer at the bottom of this file):

_You will get 20 peso right now, but I will give you 80 peso if you wait for like another 2 hours, which will you choose if you have a patience (your discount factor) of 0.6? What will you choose._

## Station B (Partner 2)

**Explore:**

B1:

Deterministic:

Right: 100

Stochastic:

Right: 59 Up: 41

Right: 115 Up: 85

B2:

With 0.5: There are two arrows now, which means that both actions have some probability of roughly 50%.

B3:

The value of the cell next to the trophy is -1. The value of the cell where the agent starts is -8. The value of -8 in steps means that you are at the farthest point from the trophy, which is also the same value where the agent starts .

**Verify:** (each checkable AI answer, ✅/❌ and why)

✅, The model said that on average, 70 out of 100 will be right. It said that most runs will land roughly between 61 and 79. It is correct in that regard because with more samples, the counts land near 70 but never exactly 70 because each action is a random draw.

✅, The AI said that “This robot is model-free. The slide explicitly notes that the agent learns by "trying and getting feedback" over episodes (39 episodes shown, with =0.05 exploration), updating numeric state/value estimates and action arrows directly from trial-and-error experience rather than using a pre-given or learned model of the environment's dynamics.” Comparing it to slide 13’s definition, it is clearly correct as it does indeed learn optimal policy or value functions through trial and error.

**Summary (3 bullets):**

- The policy is the strategy of an agent. It is how it chooses actions based on the state that it is in. It can be Deterministic (same action per state) or Stochastic (Gives probability values of actions).
- Value functions help change policies based on future reward. It tells the agent whether a state or a state/action pair yields high reward.
- A model is the agent’s representation of how the environment works. A Model-based RL is given an existing model and plans while a Model-Free RL uses trial and error to learn.

**Quiz question for Partner 2** (answer at the bottom of this file):

_What does a stochastic policy output compared to a deterministic policy?_

## Station C (Partner 1)

**Explore:**

C1: Agent was at s₈ and trying Right 100 times resulted in 93 times went as intended and slipped 7 times.
Agent on s₃, the average reward is -0.89, the reward was negative because the agent did move to the right 89 times but it was through a wall and because of it, the agent got negative scores because it hit a wall.

C2: Right Value action is 9.00, Up value action is 0.5, left value action is 0.5, and down value action is -0.57

C3:
V(s₁) = 6.96, V(s₅) = 8.68, V(s₈) = 9.78, V(s₃) = 4.67 and the arrows are going to the left

**Verify:**

❌, The correct values are Right 9.00, Up 0.50, Left 0.50, and Down −0.57. DeepSeek only got Up right.

❌, DeepSeek correctly chose Left because Down has a 90% chance of hitting the cliff. Its mistake was saying the agent could slip into the goal. The only slip from Down is into \(s_2\).

✅, Slide 19: With the cliff on, the slide shows \(Q(s_3,\text{Down}) = -9.000\) at Sweep 0. This matches DeepSeek’s 90% cliff chance because \(0.90 \times (-10) = -9\). The possible slip into \(s_2\) adds 0 at Sweep 0.

**Summary (3 bullets):**

- Moves can slip, so the agent considers every possible outcome.
- A Q-value combines the immediate reward and the discounted future rewards. The agent picks the action with the highest Q-value.
- At $s_3$, the cliff makes Down risky. The agent chooses Left because it has a better expected return.

**Quiz question for Partner 2** (answer at the bottom of this file):

_What are the optimal policy in the 3 by 3 grid? Give the states._

## Station D (Partner 2)

**Explore:**

- D1: s₁ → Left · s₂ → Right · s₃ → tie (either) · s₄ → Left

- D2: 40,000 Q-values. With 84x84 there are roughly ≈ 10^16,992 possible states

- D3: The Value network outputs a single number while the Policy network outputs a probability for each action.

- D4: The algorithms PPO, DDPG, and SAC

**Verify:** (each checkable AI answer, ✅/❌ and why)

✅, In slide 23, it isn’t rounded up. The AI’s algorithm and answer looks right but it is rounded up so I would count it as right.

❌, Not entirely. Based on the use case on slide 27, PPO is best used for MuJoCo Robotics simulations and complex 3d navigation. A better approach would be DQN or DDQN which better handles discrete actions like chess

**Summary** (3 bullets):

- Traditional RL use tables to store state-action pairs. A DRL agent uses DNN to handle complex high-dimensional inputs.
- DNNs serve as non-linear function approximators for the Policy and Value functions. It is split into a Policy Network ("actor") that selects and does the actions which are updated using Policy gradients and Value Network ("critic") that evaluates the "actor's" performance which is updated using Temporal Difference learning
- DRL algorithms fall into 3 main families: Value-Based (e.g., DQN, DDQN, which has high sample efficiency), Policy-Based (e.g., REINFORCE, which naturally handles continuous actions and learns stochastic policies), Actor-Critic (combines both to stabilize the cons, e.g., PPO, DDPG, SAC)

**Quiz question for Partner 2** (answer at the bottom of this file):

_Suppose an agent navigates a 50x50 grid world where each grid cell is a distinct state and the agent can choose from 4 actions (Up, Down, Left, Right) in every state. How many total Q(s,a) values are in the Q-table?_

## Teach-backs

For each station: the claim the listener checked, slide, ✅/❌, listener's initials; the quiz answer and whether it was right.

**Station A**: Reinforced learning is a feedback loop where the agent interacts with its environment and get rewarded (or not)., slide 3, ✅, JMSE; It is better to wait for 2 hours to get 28.8 rather than instantly getting 20 right now G(now) = 20 _ y^0 = 20, G(later) = 80 _ 0.6^2 = 80 _ 0.36 = 80 _ 0.36 = 28.8. Correct

**Station B**: Value functions help change policies based on future reward. It tells the agent whether a state or a state/action pair yields high reward., slide 12, ✅, VEMJ; The stochastic policy will output a probability distributions of your choices/actions while deterministic policy will output or choose the same action again and again. Correct

**Station C**: An agent will choose the action with the highest reward., slide 17, ✅, JMSE; The full optimal policy based on the 3x3 grid is: $\pi(s_1)$ = Down / Right $\pi(s_2)$ = Down $\pi(s_3)$ = Down $\pi(s_4)$ = Right $\pi(s_5)$ = Down / Right $\pi(s_6)$ = Down $\pi(s_7)$ = Right $\pi(s_8)$ = Right. Correct

**\*Station D**: DRL algorithms fall into 3 main families: Value-Based (e.g., DQN, DDQN, which has high sample efficiency), Policy-Based (e.g., REINFORCE, which naturally handles continuous actions and learns stochastic policies), Actor-Critic (combines both to stabilize the cons, e.g., PPO, DDPG, SAC)., slide 27, ✅, VEMJ; 10,000 Q-values. Correct

## Catch the AI

Prompt: Explain [*a screenshot of slide 17*]

What the AI said: Excerpt from DeepSeek’s reply

> ### 3. The Everyday Analogy (The Bellman Equation)
>
> Think of V(s) as the **"Attractiveness"** of a square.
>
> - The green square S₉ has an instant +10 reward. So, its Attractiveness is 10.
> - What about square S₆? Its immediate reward is 0. **But if you move Right from S₆, you go to S₉.** So, S₆'s Attractiveness becomes 0 + 0.9 × 10 = 9.
> - What about S₅? Its immediate reward is 0. But it is next to S₆, so it inherits S₆'s score: 0 + 0.9 × 9 = 8.1.
> - _Boom._ The value of the +10 reward "ripples" backward through the grid, shrinking by 10% (your γ) at every step. The agent just follows the trail of highest numbers.

Why it’s wrong: S₉ is directly below S₆, so the intended move to reach it is **Down**. The intended **Right** move hits the wall.

## Exit ticket (each partner alone, no AI)

**Partner 1:**

- E1: The four things in the agent-environment loop are state, action, reward, and the transition probability. The reward is the one guiding the agent’s learning.

- E2: 8 × (0.9)⁰ = 8 while 10 × (0.9)³ = 7.29. So the +8 now is more worth it than the +10 in three steps later.

- E3: The agent did not walk past the cliff because it will receive a negative reward, going around the longer path gives a better payoff

- E4: We can’t store a Q-table for an Atari game because the state space is too high dimension, so therefore we use a deep Q-network (DQN)

**Partner 2:**

- E1: The 4 things in the agent-environment loop are the agent, environment, state and reward, action. Only the reward is needed for it's learning signal.

- E2: G(now) = 8 x (0.9)^0 = 8 and G(later) = 10 x (0.9)^3 = 7.29. The +8 right now is better than +10 later

- E3: Because it will receive less reward than taking the longer and safer way.

- E4: Because the state space is too high and we can't maintain it in a table so we use DNN.

## Quiz answers

**Station A**

- It is best to wait for 2 hours than getting the reward instantly using the equation G(rn) = 20 _ y^0 = 20, G(later) = 80 _ 0.6^2 = 80 _ 0.36 = 80 _ 0.36 = 28.8

**Station B**

- A stochastic policy outputs probability values over actions.

**Station C**

- The optimal policy is are: π(s1) = Right, π(s2) = Right, π(s3) = Down and π(s8) = Right.

**Station D**

- 10,000 Q-values using the formula $50 \times 50 = 2{,}500\text{ states}$
  $2{,}500\text{ states} \times 4\text{ actions} = 10{,}000\text{ Q-values}$
