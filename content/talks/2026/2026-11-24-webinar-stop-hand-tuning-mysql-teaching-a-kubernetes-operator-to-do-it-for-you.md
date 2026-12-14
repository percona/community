---
id: SPEAK-3363
jira: SPEAK-3363
title: 'Webinar: Stop Hand-Tuning MySQL: Teaching a Kubernetes Operator to Do It for
  You'
layout: single
speakers:
- kate_obiidykhata
talk_url: https://oursqlfoundation.org/community/webinars/autopilot-mysql-kubernetes-operator/
presentation_date: '2026-11-24'
presentation_date_end: ''
presentation_time: '10:00'
room: ''
talk_year: '2026'
event: Independent Webinar
event_jira: ''
event_status: Accepted
event_date_start: '2026-11-24'
event_date_end: ''
event_url: https://oursqlfoundation.org/community/webinars/autopilot-mysql-kubernetes-operator/
event_location: ''
talk_tags:
- MySQL
slides: ''
video: ''
images:
- talks/2026/2026-11-24-webinar-stop-hand-tuning-mysql-teaching-a-kubernetes-operator-to-do-it-for-you.png
---
Ask ten DBAs how to size innodb_buffer_pool_size and you’ll get ten formulas — and none of them survive Kubernetes, where resources change with a one-line YAML edit and yesterday’s carefully tuned config is today’s OOMKill. Meanwhile, most MySQL clusters on Kubernetes still run near-default configurations, wasting the memory and CPU they’re allocated.

In this session, Kate Obiidykhata introduces Autopilot Mode in the Percona Operator for MySQL. The operator derives a full production-grade MySQL configuration — InnoDB buffer pool and redo log, session buffers, connection limits, Group Replication settings — from each cluster’s actual CPU, memory, and a declared workload profile. It’s on by default, and it re-tunes automatically every time resources change: scale the pod, and the config follows.

Kate covers:

how tuning formulas that assumed dedicated hardware had to change for containers — sidecars, limits vs. requests, headroom for OOM safety

how an open source configuration calculator was embedded into the operator’s reconcile loop without causing restart storms

where the boundary lies between what automation should decide and what stays in the DBA’s hands

Kate has 11 years of experience across Linux security, open source infrastructure, web hosting, and enterprise systems, helping financial institutions, cloud providers, and multi-regional enterprises run open source platforms in production.