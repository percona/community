---
id: SPEAK-3554
jira: SPEAK-3554
title: 'Replicate from the Archive: Percona Binlog Server as a MySQL Replication Source'
layout: single
speakers:
- yura_sorokin
talk_url: https://fosdem.org/2027/schedule/event/fosdem-2027-12495-replicate-from-the-archive-percona-binlog-server-as-a-mysql-replication-source/
presentation_date: '2027-01-31'
presentation_date_end: ''
presentation_time: '11:55'
room: UD2.218A (The M-ecosystem)
talk_year: '2027'
event: FOSDEM 2027
event_jira: SPEAK-2961
event_status: Accepted
event_date_start: '2027-01-30'
event_date_end: '2027-01-31'
event_url: https://fosdem.org/2027/
event_location: Brussels
talk_tags:
- free-software
- open-source
slides: ''
video: ''
images:
- talks/2027/2027-01-31-replicate-from-the-archive-percona-binlog-server-as-a-mysql-replication-source.png
---
Point-in-time recovery is only as good as your binary log archive. Many MySQL teams still collect binlogs with mysqlbinlog --read-from-remote-server --raw and some glue scripts. That tool can only write to local disk, and making it restart, resume and upload reliably is left to you.

Percona Binlog Server (PBS) is a new open-source (GPL-2.0) tool built to close that gap. It connects to Oracle MySQL or Percona Server for MySQL as a replication client and streams binary log events to a local filesystem or to S3-compatible object storage such as AWS S3 or MinIO. It runs as a single process with one configuration file, with no separate archiver or uploader daemons. It can collect binlogs using either position-based or GTID-based replication. After a restart it resumes from the last completed position, and it flushes only at transaction boundaries, so stored binlog files never contain partial transactions.

PBS also works in the other direction: it speaks the MySQL protocol and can act as a replication source in more complex topologies. It accepts multiple client connections, handles authentication, answers simple SELECT and SET queries, and serves stored binlogs to replicas in both position-based and GTID-based modes.

In this talk we'll look at the architecture, show how to collect binlogs events from a remote MySQL source and replicate from PBS to a MySQL replica. We will also walk through real-world scenarios: continuous archiving for point-in-time recovery, long binlog retention without growing the primary's disk, faster PITR by replicating from PBS instead of piping mysqlbinlog, offloading binlog traffic from the primary, lightweight cross-region relays for DR, and rebuilding replicas after the primary has purged old binlogs.