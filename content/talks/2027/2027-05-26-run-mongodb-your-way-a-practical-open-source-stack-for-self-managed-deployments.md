---
id: SPEAK-3566
jira: SPEAK-3566
title: 'Run MongoDB Your Way: A Practical Open-Source Stack for Self-Managed Deployments'
layout: single
speakers:
- puneet_kala
talk_url: https://devdayseurope.eu/
presentation_date: '2027-05-26'
presentation_date_end: ''
presentation_time: ''
room: ''
talk_year: '2027'
event: DevDays Europe 2027
event_jira: SPEAK-3497
event_status: Accepted
event_date_start: '2027-05-25'
event_date_end: '2027-05-28'
event_url: https://devdayseurope.eu/
event_location: Riga
talk_tags:
- MongoDB
slides: ''
video: ''
images:
- talks/2027/2027-05-26-run-mongodb-your-way-a-practical-open-source-stack-for-self-managed-deployments.png
---
John leads a platform team preparing to run MongoDB on its own infrastructure. The team wants control over its data, encryption keys, and user access. It also wants to inspect the software it runs and choose its own cloud provider, storage, and AI models.

The session follows John through the decisions his team has to make. Which MongoDB distribution supports LDAP, encryption at rest, and auditing? How can the team prove its backups can be restored? How long can the application keep accepting writes during a migration, and what should the team check before switching over? Can it add vector search and AI features without a managed service?

The session uses Percona Server for MongoDB, Percona Backup for MongoDB, Percona ClusterSync for MongoDB, and Percona Search for MongoDB to work through those questions. It covers where each tool fits, what shipped in the past year, and which limitations to plan for.

Attendees leave with a reference architecture, a pre-migration checklist, and a first step that fits their setup, whether they run MongoDB Community, use a managed service, or are adding AI features.