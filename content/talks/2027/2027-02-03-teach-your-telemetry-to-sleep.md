---
id: SPEAK-3777
jira: SPEAK-3777
sync: skip
title: Teach your telemetry to sleep
layout: single
speakers:
- evgeniy_patlan
talk_url: https://osoday.com/
presentation_date: '2027-02-03'
presentation_date_end: ''
presentation_time: ''
room: ''
talk_year: '2027'
event: Open Source Observability Day 2027
event_jira: SPEAK-3501
event_status: Accepted
event_date_start: '2027-02-03'
event_date_end: '2027-02-03'
event_url: https://osoday.com/
event_location: Ghent
talk_tags:
- Observability
- Machine Learning
- OpenTelemetry
slides: ''
video: ''
images:
- talks/2027/2027-02-03-teach-your-telemetry-to-sleep.png
---
Every team running production services pays for telemetry it rarely looks at. Detailed metrics, high-cardinality labels and full tracing make an incident easy to explain afterwards, but paying for them through every calm hour is hard to justify. So most teams turn detail down with static settings, and some add threshold rules that turn it back up when an alert fires. By then the first minute of the incident has passed, and that minute is usually the part needed for root cause.

This talk treats the choice of what to collect as a series of decisions whose effects show up later, which is the problem reinforcement learning was built for. The approach comes from my PhD research on autonomous scaling of distributed databases. There, a deep Q-network agent with a 15-metric state and five actions (remove two replicas, remove one, hold, add one, add two) learned to balance SLA violations, resource cost and stability, and raised performance at peak load from 50.3% to 93.6%. The telemetry agent keeps the same structure and changes the knob.

Every five seconds, one small network shared by all services picks a telemetry level for each service. A level bundles three settings: the scrape interval (30 s down to 2 s), the metric groups kept (a small core set, a few hundred per-route series, or a few thousand high-cardinality debug series), and the share of traces sampled (0.5% to 100%). The agent sees 12 numbers per service, all taken from telemetry it chose to collect itself. When it runs lean, its own view of the system is stale, and it has to learn to account for that.

The reward is where the trade-off is written down. Every sample and span has a cost, and being blind during an incident costs far more. Running lean in the 30 seconds before an incident starts is also penalised, and this is what teaches the agent to act early. That penalty can only be computed in hindsight, at the end of a training episode, so it never appears in the state. The agent has to learn which early signs come before trouble.

The agent uses no pretrained or public model and no ML framework. The network, backpropagation, optimiser and DQN loop are about 170 lines of NumPy, and training on 300 simulated hours takes about four minutes on a laptop CPU. The simulator is calibrated from the real system and models observation as well as load, because data refreshes only at scrape time. Without that, the agent would learn that lean telemetry costs nothing.

Evaluation runs on a containerised bench with three chained services, bursty heavy-tailed load and injected faults. Every policy sees the same load and the same faults. Across two real runs (50 minutes, 11 incidents), the agent and hand-written threshold rules both cut telemetry volume by about 95% compared with collecting everything. The agent kept all 11 incidents diagnosable, against 10 for the rules, and in the longer run its own telemetry showed the breach after 7.5 s, against 12 s. On cost the two traded places: the agent used 27% less than the rules in one run and about 45% more in the other. It also changes level far more often than the rules, and a guard rail that delays lowering detail did not fix that. The talk presents these numbers as measured, including the part that does not work yet.

Attendees leave with a way to frame telemetry as levels, state and reward, a reward design that gets an agent to act before the alert, the problems we hit moving from simulator to real system, and an open repository that builds, trains and benchmarks the agent in Docker with one command. No ML background is needed.