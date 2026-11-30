---
id: SPEAK-3408
jira: SPEAK-3408
title: 'Architecture Without Gatekeepers: Decoupling for Neutrality'
layout: single
speakers:
- kate_obiidykhata
talk_url: https://events.linuxfoundation.org/kubecon-cloudnativecon-north-america/program/schedule/
presentation_date: '2026-11-09'
presentation_date_end: ''
presentation_time: '10:08'
room: Regency Ballroom B-D
talk_year: '2026'
event: Kubecon NA 2026
event_jira: SPEAK-1526
event_status: Done
event_date_start: '2026-11-09'
event_date_end: '2026-11-12'
event_url: https://events.linuxfoundation.org/kubecon-cloudnativecon-north-america-2026/
event_location: Salt Lake City
talk_tags:
- Kubernetes
- Open-Source
- Video
slides: ''
video: https://www.youtube.com/watch?v=-qTOqQrBe94
youtube_id: "-qTOqQrBe94"
images:
- talks/2026/2026-11-09-architecture-without-gatekeepers-decoupling-for-neutrality.png
---
Open source only works if the community can contribute without hitting a wall. We realized our architecture at OpenEverest was unintentionally biased toward specific tools, so we rebuilt it. I'll share how we moved to a modular plugin system that decouples our core from specific operators. By supporting everything from Valkey to competing Postgres flavors, we've eliminated vendor lock-in and ensured the community—not the architecture—dictates the project's future.