---
title: "Write for the Percona Community"
date: "2026-05-22T11:00:00+00:00"
tags: ['Community', 'Percona', 'Open Source', 'MySQL', 'PostgreSQL', 'MongoDB', 'MariaDB', 'Valkey']
categories: ['Community']
authors:
  - laura_czajkowski
images:
  - blog/2026/05/laura_blog_cover.jpg
slug: write-for-percona-community
aliases:
  - /blog/write-for-percona-community/
---

You've fixed something gnarly in production this year. You've migrated a database that nobody wanted to touch. You've built something on top of Percona Operators, or Percona Toolkit, or Percona Monitoring and Management (PMM), and you've learned things along the way that aren't written down anywhere yet.

Write it up. Open a pull request, and we will review it and publish it if it fits the blog.

> **The Percona Community Writers Program has closed.** It ran for about six months and paid $350 for each published post. Since mid-October 2026, the program has not accepted new paid submissions. The blog itself is still open. You can write about what you have built or fixed, open a pull request, and it joins the same review queue as every other post. The steps are in our [guide to publishing on the community blog](https://percona.community/blog/2022/02/10/how-to-publish-blog-post/).

## What we want to read

Anything you've done with the Percona stack, or alongside it, that another engineer would learn from. Some directions to consider:

- **Percona Operators**: running databases on Kubernetes, scaling decisions, upgrade paths, what surprised you
- **Percona Toolkit**: how you use specific tools in your day-to-day, scripts you've built around them, edge cases
- **Migrations**: moving between versions, between database engines, on-premises to cloud, the parts that aren't in the docs
- **Troubleshooting**: a real incident, what you saw, what fixed it, what you'd do differently
- **Percona Monitoring and Management (PMM)**: dashboards you've built, alerts that actually catch things, integrations
- **Databases themselves**: MySQL, PostgreSQL, MongoDB, MariaDB, Valkey, anything in the open source database world you're hands-on with

We're not only interested in posts about Percona solutions. If you're active in the wider open source database community, contributing to MySQL, PostgreSQL, Valkey, or anywhere else, we want to hear about that work too. Your projects, your perspective, your hard-won opinions.

## Posts from the Writers Program

Thank you to everyone who wrote for the program. These are the posts it published in 2026:

- 2026-08-20: [The curious case of timezone inconsistencies between PgBouncer and Patroni Cluster](https://percona.community/blog/2026/08/20/timezone-inconsistencies-pgbouncer-patroni/) by Andrea Gnemmi
- 2026-09-07: [ProxySQL HA with BGP ECMP Anycast](https://percona.community/blog/2026/09/07/proxysql-ha-with-bgp-ecmp-anycast/) by Isobel Smith and Marno Krahmer
- 2026-09-08: [A Fail-Fast PostgreSQL Migration Preflight for CI](https://percona.community/blog/2026/09/08/postgresql-migration-preflight-ci/) by Yi
- 2026-09-10: [The Perfect Serve: What Tennis Taught Me About Reading PMM Like a Coach Instead of Guessing](https://percona.community/blog/2026/09/10/the-perfect-serve/) by Shivank Pandey
- 2026-09-14: [Prove the Backup: A Percona Distribution for PostgreSQL Restore Drill on Windows](https://percona.community/blog/2026/09/14/percona-postgresql-restore-drill-on-windows/) by Jack VanSickle
- 2026-09-16: [PostgreSQL as a Workflow Engine: Building Reliable Long-Running AI Jobs Without Kafka](https://percona.community/blog/2026/09/16/postgresql-workflow-engine-long-running-jobs/) by Chandan Shukla
- 2026-10-08: [Step by Step: ProxySQL HA with BGP ECMP Anycast](https://percona.community/blog/2026/10/08/step-by-step-proxysql-ha-with-bgp-ecmp-anycast/) by Isobel Smith and Marno Krahmer
- 2026-10-13: [One query to audit the PostgreSQL row-level security an AI app builder wrote for you](https://percona.community/blog/2026/10/13/postgresql-rls-audit-ai-app-builder/) by Oleg Naryzhnykh
- 2026-10-15: [Retry-safe webhook ingestion with PostgreSQL: duplicates, concurrent requests and old snapshots](https://percona.community/blog/2026/10/15/retry-safe-webhook-ingestion-postgresql/) by Aslan Akhmetov
- 2026-10-20: [Prove your PostgreSQL restore before a Kubernetes migration](https://percona.community/blog/2026/10/20/prove-postgresql-restore-before-kubernetes-migration/) by Timothy Olaleke
- 2026-10-27: [Catch Lost Updates Before Release: A Two-Client PostgreSQL Test on Windows](https://percona.community/blog/2026/10/27/catch-lost-updates-before-release/) by Jack VanSickle
- 2026-10-29: [Getting Started with Percona PostgreSQL Operator](https://percona.community/blog/2026/10/29/getting-started-with-percona-postgresql-operator/) by Neil Armitage
- 2026-11-04: [Why Webhook Deduplication Isn't Enough](https://percona.community/blog/2026/11/04/webhook-deduplication-isnt-enough/) by Yananai Chiwuta
- 2026-11-12: [PostgreSQL restores: preserve ownership and grants, or remap them deliberately](https://percona.community/blog/2026/11/12/postgresql-restore-ownership-acls-default-privileges/) by Haifeng Cheng
- 2026-11-30: [Getting Started with Percona PXC Operator](https://percona.community/blog/2026/11/30/getting-started-with-percona-pxc-operator/) by Neil Armitage

## Standards

Every submission is reviewed by the community team for technical accuracy and grammar before it goes live. We're not gatekeeping. We're making sure your name goes on something solid.

The post needs to read as your own work. If you used AI to help draft it, say so in the post.

## How to start

Read the [publishing guide](https://percona.community/blog/2022/02/10/how-to-publish-blog-post/). It walks through forking the repository, adding your post and contributor card, and opening a pull request, including for people new to Git.

You don't need to be a published writer. You need to have done something and be willing to explain how. A 900-word post about how you debugged a replication lag issue last quarter is more valuable than a 3,000-word survey of the database landscape.

## Topics we would still like to read

Not sure where to start? Here are some directions we'd love to see covered. Pick one, narrow it down to something you've actually done, and open a pull request.

**Databases**

- Automating database setup for production in under a few hours
- Backup and disaster recovery strategies that hold up
- Failure stories: what broke, what you learned

**DevOps and reliability**

- Database Reliability Engineering (DBRE) in practice
- Site Reliability Engineering (SRE) applied to databases
- Monitoring and SLAs that mean something
- Useful scripts you actually run in production
- Testing and QA for database changes

**Distributed computing**

- Consensus algorithms and real-world implementations
- Synchronous vs asynchronous replication: trade-offs and where each fits

**How-tos**

- Moving from a single node to a cluster (any DB engine)
- Batch processing patterns
- Stream processing patterns
- Metrics that actually tell you something

**Open source**

- Measuring your open source project's success
- Bug squashing done right
- Licensing: what to know before you pick one
- Vendor lock-in and how to spot it early

## Content Ownership and Licensing

Contributors to the Percona Community Blog retain copyright of their work. By submitting content, authors grant Percona a non-exclusive, worldwide, royalty-free license to publish, distribute, and promote the content as part of the Percona Community platform. Unless otherwise specified, all community blog posts are published under the Creative Commons Attribution 4.0 International (CC BY 4.0) license.
