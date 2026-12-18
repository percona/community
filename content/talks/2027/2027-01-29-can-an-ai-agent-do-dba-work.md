---
id: SPEAK-3717
jira: SPEAK-3717
sync: skip
title: Can an AI Agent Do DBA Work?
layout: single
speakers:
- vadim_tkachenko
talk_url: https://sessionize.com/api/v2/5fn11w3x/view/Sessions
presentation_date: '2027-01-29'
presentation_date_end: ''
presentation_time: '14:30'
room: Room 1
talk_year: '2027'
event: MySQL Belgian Days 2027
event_jira: SPEAK-3137
event_status: Accepted
event_date_start: '2027-01-28'
event_date_end: '2027-01-29'
event_url: https://www.mysql.com/news-and-events/events/mysql-belgian-days-2027/
event_location: Brussels
talk_tags:
- MySQL
- AI
slides: ''
video: ''
images:
- talks/2027/2027-01-29-can-an-ai-agent-do-dba-work.png
---
AI agents can now run shell commands. So can one install MySQL, set up replication and fix what breaks, without a DBA watching? And if it can, how long does it take and what does it cost?

In this talk we look at exactly that. I give different LLMs, mostly open-weight, the same DBA tasks in plain English. They install MySQL, set up MySQL replication with encrypted traffic, and handle one request that can't be done. A harness runs the commands each model proposes on real servers. It records whether the task finished, how long it took, how many steps it needed and what it cost.

You will see which models finished the tasks and where they failed. You will also see where they quietly did something other than what was asked, and how to compare them on time and cost. All the code is open source, so you can run the same tests with your own models and tasks.