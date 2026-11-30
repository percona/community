---
id: SPEAK-2215
jira: SPEAK-2215
title: What Databases Reveal About the True Cost of Kubernetes
layout: single
speakers:
- peter_zaitsev
talk_url: https://nerdearla.com/en/mexico/
presentation_date: '2026-11-19'
presentation_date_end: ''
presentation_time: '12:15'
room: Expo Reforma - Av. Morelos 67 Colonia Juárez - CDMX
talk_year: '2026'
event: Nerdearla México 2026
event_jira: SPEAK-2089
event_status: Done
event_date_start: '2026-11-18'
event_date_end: '2026-11-20'
event_url: https://nerdearla.mx
event_location: Mexico City
talk_tags:
- Kubernetes
- Opensource
- developer-conference
- spanish
- web
- Video
slides: ''
video: https://www.youtube.com/watch?v=t7kt9ZCWWlw
youtube_id: t7kt9ZCWWlw
aliases:
- /talks/2026/2026-11-18-what-databases-reveal-about-the-true-cost-of-kubernetes
images:
- talks/2026/2026-11-19-what-databases-reveal-about-the-true-cost-of-kubernetes.png
---
Databases are among the most demanding workloads running on Kubernetes. They stress storage, observability, backup, and recovery systems in ways that many stateless applications never do.

Drawing on years of production troubleshooting and performance investigations across PostgreSQL and MySQL environments, this talk examines what databases reveal about the operational realities of Kubernetes.

We'll discuss common failure patterns, the strengths and limitations of database operators, performance expectations versus production behavior, and why many database incidents originate in the surrounding platform rather than the database itself.

This is not a talk about whether databases belong on Kubernetes. Instead, it is a practical look at the tradeoffs, complexity, and operational costs that emerge when stateful systems meet cloud-native infrastructure.

Attendees will leave with a framework for evaluating database platform decisions based on reliability, performance, and operational cost.