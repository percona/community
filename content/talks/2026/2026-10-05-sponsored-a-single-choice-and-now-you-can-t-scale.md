---
id: SPEAK-3417
jira: SPEAK-3417
title: 'Sponsored: A Single Choice and Now You Can''t Scale'
layout: single
speakers:
- kyle_davis
talk_url: https://valkeyconf2026.sched.com/2026-10-05
presentation_date: '2026-10-05'
presentation_date_end: ''
presentation_time: '14:15'
room: Chamber Hall, Level 3
talk_year: '2026'
event: ValkeyConf 2026
event_jira: SPEAK-1222
event_status: Done
event_date_start: '2026-10-05'
event_date_end: ''
event_url: https://events.linuxfoundation.org/valkeyconf/
event_location: Prague
talk_tags:
- Valkey
- Video
slides: ''
video: https://www.youtube.com/watch?v=D71Pcpk4Al8
youtube_id: D71Pcpk4Al8
images:
- talks/2026/2026-10-05-sponsored-a-single-choice-and-now-you-can-t-scale.png
---
A single early choice can keep an application from scaling: building against a standalone Valkey server and assuming it will move to cluster mode later.

Many applications are developed against a default single-node setup, with no high availability, TLS, or clustering. Some clients lack solid cluster support or use a different syntax for each mode. Multi-key commands such as MGET, and DEL with several keys, work on a standalone server and fail once those keys land in different hash slots.

Percona built a proxy that looks like a standalone server to the application and connects to a sharded cluster behind it. The proxy has been approved to become part of the Valkey project.