---
id: SPEAK-3715
jira: SPEAK-3715
sync: skip
title: 'Keeping Percona Toolkit Up to Date: Technical and Maintenance Challenges'
layout: single
speakers:
- sveta_smirnova
talk_url: https://sessionize.com/api/v2/5fn11w3x/view/Sessions
presentation_date: '2027-01-28'
presentation_date_end: ''
presentation_time: '16:00'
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
- MySQL
slides: ''
video: ''
images:
- talks/2027/2027-01-28-keeping-percona-toolkit-up-to-date-technical-and-maintenance-challenges.png
---
Percona Toolkit is one of the most widely used toolsets in the MySQL ecosystem. Thousands of DBAs and DevOps engineers rely on it daily. Yet keeping a mature open-source tool relevant requires solving two intertwined problems: maintaining an active, healthy contributor community and adapting to breaking changes introduced by supported database vendors. This is especially challenging if your command consists of a single person: yourself.

When I took ownership of Percona Toolkit in 2022, I expected to simply add a few requested features. Instead, I found years of backlog, disabled regression tests, outdated terminology, and a community unsure if their pull requests would ever be reviewed. Many external patches lacked tests or didn't meet coding standards. Rather than closing them, I restored regression testing, established consistent reviews, and worked collaboratively with contributors to refine their patches, transforming the project into a genuinely community-driven effort without increasing headcount.

This paid off when I had to perform major technical upgrades: first migrating Percona Toolkit to support MySQL 8.4 (removing legacy MASTER/SLAVE terminology) and then adding MySQL 9.7 support, which also introduced changes that broke code designed for earlier MySQL versions.

In this talk, designed for both core MySQL engineers and application maintainers, I will focus on the impact of breaking backward compatibility and effective ways of working with the community, so that changes from different sources are applied to the product smoothly.