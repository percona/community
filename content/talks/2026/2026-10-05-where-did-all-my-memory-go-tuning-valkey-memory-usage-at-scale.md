---
id: SPEAK-3418
jira: SPEAK-3418
title: Where Did All My Memory Go? Tuning Valkey Memory Usage at Scale
layout: single
speakers:
- edith_puclla
- hieu_nguyen
talk_url: https://valkeyconf2026.sched.com/2026-10-05
presentation_date: '2026-10-05'
presentation_date_end: ''
presentation_time: '12:10'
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
video: https://www.youtube.com/watch?v=3l_9XHq3Esw
youtube_id: 3l_9XHq3Esw
images:
- talks/2026/2026-10-05-where-did-all-my-memory-go-tuning-valkey-memory-usage-at-scale.png
---
Each Valkey datatype can be stored in a compact encoding or a full structure, depending on how many elements a key has and how long the values are. The compact form saves memory. One extra character can push a hash field past hash-max-listpack-value, 64 by default, and switch the key to a hashtable.

At scale the difference is large. In an example Kyle Davis published, raising that value limit to 128 shrank a dataset from 100 GB across five nodes to 59 GB across three.

This talk demos an open source encoding analyzer that scans a dataset and reports which encoding each key uses and how field lengths are distributed. It works with key prefixes and cluster mode, and it writes Markdown or JSON. Measure first and test the change in staging: existing keys do not convert back without a reload.