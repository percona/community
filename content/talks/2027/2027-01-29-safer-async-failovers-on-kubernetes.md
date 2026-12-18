---
id: SPEAK-3403
jira: SPEAK-3403
sync: skip
aliases:
- /talks/2027/2027-01-28-safer-async-failovers-on-kubernetes/
title: Safer Async Failovers on Kubernetes
layout: single
speakers:
- ege_gunes
talk_url: https://sessionize.com/api/v2/5fn11w3x/view/Sessions
presentation_date: '2027-01-29'
presentation_date_end: ''
presentation_time: '10:35'
room: Room 2
talk_year: '2027'
event: MySQL Belgian Days 2027
event_jira: SPEAK-3137
event_status: Accepted
event_date_start: '2027-01-28'
event_date_end: '2027-01-29'
event_url: https://www.mysql.com/news-and-events/events/mysql-belgian-days-2027/
event_location: Brussels
talk_tags: []
slides: ''
video: ''
images:
- talks/2027/2027-01-29-safer-async-failovers-on-kubernetes.png
---
Asynchronous replication on Kubernetes introduces unique challenges for availability and consistency. Nobody wants to lose committed transactions but who really wants to accept multiple hours of downtime to prevent the data loss?

In this talk, I'll present the challenges with async failovers on Kubernetes and talk about ways to make it safer using Orchestrator and automation.