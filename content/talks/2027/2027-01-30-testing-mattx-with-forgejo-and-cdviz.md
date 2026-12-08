---
id: SPEAK-3488
jira: SPEAK-3488
title: Testing MattX with ForgeJo and CDViz
layout: single
speakers:
- kris_buytaert
talk_url: https://fosdem.org/2027/
presentation_date: '2027-01-30'
presentation_date_end: ''
presentation_time: ''
room: Testing and Continuous Delivery
talk_year: '2027'
event: FOSDEM 2027
event_jira: SPEAK-2961
event_status: Accepted
event_date_start: '2027-01-30'
event_date_end: '2027-01-31'
event_url: https://fosdem.org/2027/
event_location: Brussels
talk_tags: []
slides: ''
video: ''
images:
- talks/2027/2027-01-30-testing-mattx-with-forgejo-and-cdviz.png
---
This is the story of how we significantly increased the feature set and the quality of a mostly GenAI generated codebase by writing tests, automating their runs on ForgeJo and publishing reports.

MattX is a kernel module level SSI implementation. We build a multi distro, multi cluster test suite that over the course of multiple months made the project evolve from failing all of our test cases, to passing them. We'll also cover how we integrated CDViz into our workflow but still kept it platform agnostic.