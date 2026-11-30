---
id: SPEAK-3420
jira: SPEAK-3420
title: Optimization for InnoDB buffer pool LRU mutex contention
layout: single
speakers:
- pawel_olchawa
talk_url: https://github.com/mysql/mysql-community/issues/155
presentation_date: '2026-11-04'
presentation_date_end: ''
presentation_time: ''
room: ''
talk_year: '2026'
event: November 2026 MySQL Contributor Summit
event_jira: SPEAK-3415
event_status: Done
event_date_start: '2026-11-04'
event_date_end: '2026-11-05'
event_url: https://blogs.oracle.com/mysql/november-2026-mysql-contributor-summit-advancing-community-collaboration
event_location: ''
talk_tags:
- MySQL
- Video
slides: ''
video: https://www.youtube.com/watch?v=WUgtY7oCdMc
youtube_id: WUgtY7oCdMc
images:
- talks/2026/2026-11-04-optimization-for-innodb-buffer-pool-lru-mutex-contention.png
---
On a memory-bound workload, InnoDB throughput drops once client connections pass the number of CPU cores. The LRU list mutex is a large part of that drop. Reads held it while registering pages, preparing buffer frames, and adding them to the list. Eviction scans also restarted from the tail of the list, so pages that could not be freed were examined again and again.

This talk covers two changes. The first shortens the time the mutex is held during page initialization, so concurrent reads can proceed. The second fixes the inverted scan condition so eviction continues from the right place instead of restarting.

The patches are in Percona Server for MySQL 8.4.11. The same change is proposed for upstream MySQL.