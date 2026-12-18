---
id: SPEAK-3551
jira: SPEAK-3551
sync: skip
title: Cheating to Get More Data into RAM
layout: single
speakers:
- peter_zaitsev
talk_url: https://sessionize.com/api/v2/5fn11w3x/view/Sessions
presentation_date: '2027-01-28'
presentation_date_end: ''
presentation_time: '14:00'
room: Room 2
talk_year: '2027'
event: MySQL Belgian Days 2027
event_jira: SPEAK-3137
event_status: Accepted
event_date_start: '2027-01-28'
event_date_end: '2027-01-29'
event_url: https://www.mysql.com/news-and-events/events/mysql-belgian-days-2027/
event_location: Brussels
talk_tags:
- mysql
slides: ''
video: ''
images:
- talks/2027/2027-01-28-cheating-to-get-more-data-into-ram.png
---
RAM is expensive, and disk is slow. For MySQL workloads, keeping as much data as possible in memory is often key to good performance. But what can we do when our database keeps growing and adding more RAM is not an affordable option?

In this talk, we will explore different ways to fit more data into memory without increasing hardware costs. We will look at InnoDB compression, data types, index design, buffer pool efficiency, and other techniques that can help reduce memory usage and disk access.

We will discuss where these approaches work well, what limitations they have, and what trade-offs we need to make between CPU usage, memory consumption, and MySQL performance.

The goal is simple: to get the MySQL performance you need at a budget you can afford.