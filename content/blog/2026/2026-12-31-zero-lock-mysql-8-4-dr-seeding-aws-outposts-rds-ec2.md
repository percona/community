---
title: "Zero-Lock MySQL 8.4 DR Seeding From AWS Outposts RDS to Self-Managed EC2 (and 5 Production Issues We Solved)"
date: 2026-12-31T00:00:00+00:00
tags: ['MySQL', 'AWS', 'Replication', 'Disaster Recovery', 'Linux', 'InnoDB']
categories:
  - MySQL
authors:
  - oluwaseun_oladele
images:
  - blog/2026/12/zero-lock-mysql-8-4-dr-seeding-architecture.jpeg
---

We needed an external Disaster Recovery (DR) replica for a busy AWS Outposts RDS MySQL 8.4 cluster, running on a self-managed EC2 Ubuntu host (`dr-mysql-01`). The dataset was 116.70 GB across 8 schemas, 191 tables, and 294.74M rows of live transactional data, and taking a logical dump directly from the production primary was off the table because of the read I/O and lock contention it would introduce.

We solved this with a two-hop pattern. Instead of touching the primary, we paused replication on an existing RDS reporting read replica (port 3309), pulled a point-in-time consistent `mysqlsh` dump from it, and resumed replication on the reporting replica as soon as the export finished. From there, we loaded the dump onto `dr-mysql-01` and used MySQL GTID auto-positioning to point the new DR node straight at the Outposts primary (port 3307).

![Zero-Lock MySQL 8.4 DR Seeding Architecture](/blog/2026/12/zero-lock-mysql-8-4-dr-seeding-architecture.jpeg)
*Figure 1: Two-hop zero-lock MySQL 8.4 DR seeding architecture from an AWS Outposts RDS reporting read replica to a self-managed EC2 instance (`dr-mysql-01`) via `mysqlsh` and GTID auto-positioning.*

Below are the exact `mysqlsh` and GTID cutover steps we used, along with five production snags we ran into on Ubuntu and MySQL 8.4, including `/tmp` `tmpfs` exhaustion, AppArmor denials, OOM kills, and endpoint security killing `curl`, plus the `performance_schema` lag watchdog we built after seeing stale `Seconds_Behind_Source` numbers.

## 1. Phase 1: Zero-Lock Point-in-Time Snapshot From a Frozen Replica

### Set 72-Hour Binlog Retention on the Primary
Before starting the dump, ensure the Outposts primary retains enough binary logs to comfortably cover export duration, network transfer, and DR import time:

```sql
mysqlsh --sql --uri "admin@<PRIMARY_HOST>:3307?ssl-mode=REQUIRED" -e "
CALL mysql.rds_set_configuration('binlog retention hours', 72);
CALL mysql.rds_show_configuration;"
```

### Freeze the Reporting Read Replica and Record GTID
Stopping replication on the reporting replica gives us a clean, point-in-time consistent dataset without ever executing `FLUSH TABLES WITH READ LOCK` against the primary:

```sql
mysqlsh --sql --uri "admin@<REPLICA_HOST>:3309?ssl-mode=REQUIRED" -e "
CALL mysql.rds_stop_replication;
SHOW REPLICA STATUS\G
SELECT @@gtid_executed;"
```

> **Checkpoint:** Record `@@gtid_executed`, `Relay_Source_Log_File`, and `Exec_Source_Log_Pos` so you can verify exact snapshot alignment after the dump completes.

### Export With MySQL Shell (`util.dump_instance`) and Unfreeze Immediately
Because replication on port 3309 is already paused, we can safely pass `"consistent": False` and stream zstd-compressed 256 MB chunks across 16 threads while excluding AWS RDS internal accounts:

```bash
mysqlsh --py --uri "admin@<REPLICA_HOST>:3309?ssl-mode=REQUIRED&compression=required&compression-algorithms=zstd" -e '
util.dump_instance("/dr_seed/seed_full", {
    "threads": 16,
    "consistent": False,
    "compression": "zstd",
    "bytesPerChunk": "256M",
    "excludeUsers": ["rdsadmin@localhost", "rdsrepladmin@%"],
    "showProgress": True
})'

# Verify dump metadata matches the frozen replica GTID
grep -i '"gtidExecuted"' /dr_seed/seed_full/@.json

# Resume replication on the reporting replica immediately
mysqlsh --sql --uri "admin@<REPLICA_HOST>:3309?ssl-mode=REQUIRED" -e "
CALL mysql.rds_start_replication;
SHOW REPLICA STATUS\G"
```

## 2. Phase 2: Preparing the Self-Managed EC2 Target

### Temporary Import Overrides (`zz-dr-replica.cnf`)
On `dr-mysql-01` (15 GiB RAM), we dropped `/etc/mysql/mysql.conf.d/zz-dr-replica.cnf` in place to match RDS SQL mode and character sets. After getting burned by earlier crashes, we kept InnoDB redo logging enabled, capped `max_connections` at 400, and temporarily held `innodb_buffer_pool_size` at `7G` during the seed (bumping it to `8G` afterward) to leave enough memory headroom for `mysqlsh` and OS page cache. We also moved `innodb_tmpdir` to `/var/lib/mysql-files` on the root volume so secondary index builds wouldn't spill into the 7.7 GB `/tmp` `tmpfs`:

```ini
[mysqld]
server_id                      = 10002
bind_address                   = 0.0.0.0
gtid_mode                      = ON
enforce_gtid_consistency       = ON
log_bin                        = mysql-bin
log_replica_updates            = OFF
binlog_expire_logs_seconds     = 259200
sync_binlog                    = 1
relay_log                      = relay-bin
relay_log_recovery             = ON
replica_parallel_workers       = 8
replica_preserve_commit_order  = ON
read_only                      = OFF  # Temporary for seed; set ON after load
super_read_only                = OFF  # Temporary for seed; set ON after load
replicate_wild_ignore_table    = mysql.rds%
sql_mode                       = STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION
default_time_zone              = '+00:00'
character_set_server           = utf8mb4
collation_server               = utf8mb4_0900_ai_ci
max_connections                = 400
event_scheduler                = OFF
innodb_buffer_pool_size        = 7G   # Temporary for seed; set 8G after load
innodb_redo_log_capacity       = 8G
innodb_log_buffer_size         = 64M
innodb_flush_method            = O_DIRECT
innodb_flush_log_at_trx_commit = 2
innodb_io_capacity             = 2000
innodb_io_capacity_max         = 4000
innodb_tmpdir                  = /var/lib/mysql-files
local_infile                   = ON   # Temporary for seed; set OFF after load
```

### Protect `mysqld` From the Linux OOM Killer and Load OS Time Zones
Two Linux-level steps save hours of debugging later: adding a systemd drop-in so the kernel protects `mysqld` under memory pressure, and loading OS time zone tables with `SET sql_log_bin = 0;` so fresh Ubuntu installations do not pollute `@@GLOBAL.gtid_executed`:

```bash
# 1. Protect mysqld from the Linux OOM killer
sudo mkdir -p /etc/systemd/system/mysql.service.d
sudo tee /etc/systemd/system/mysql.service.d/oom.conf > /dev/null << 'EOF'
[Service]
OOMScoreAdjust=-800
EOF
sudo systemctl daemon-reload

# 2. Populate mysql.time_zone* without generating local GTIDs
{ echo "SET sql_log_bin = 0;"; mysql_tzinfo_to_sql /usr/share/zoneinfo 2>/dev/null; } \
  | sudo mysql --socket=/var/run/mysqld/mysqld.sock -u root mysql
sudo mysql --socket=/var/run/mysqld/mysqld.sock -u root \
  -e "SET time_zone = 'UTC'; SELECT @@session.time_zone;"
```

## 3. Phase 3: High-Throughput Seeding With MySQL Shell

We split `util.load_dump()` into two passes: Pass 1 loads DDL and table data with deferred secondary indexes and binary logging disabled; Pass 2 resumes to import application accounts (excluding local system and RDS internal accounts) and finalize `GTID_PURGED`.

```bash
# Pass 1: Load DDL & table data with deferred secondary indexes
sudo mysqlsh --py --socket=/var/run/mysqld/mysqld.sock --user=root --password="" -e '
util.load_dump("/dr_seed/seed_full", {
    "threads": 4,
    "loadUsers": False,
    "resetProgress": True,
    "updateGtidSet": "replace",
    "skipBinlog": True,
    "deferTableIndexes": "all",
    "showProgress": True
})' 2>&1 | tee /tmp/mysqlsh_load.log

# Pass 2: Resume to load application users (RDS-safe) & finalize GTID_PURGED
sudo mysqlsh --py --socket=/var/run/mysqld/mysqld.sock --user=root --password="" -e '
util.load_dump("/dr_seed/seed_full", {
    "threads": 4,
    "loadUsers": True,
    "updateGtidSet": "replace",
    "skipBinlog": True,
    "deferTableIndexes": "all",
    "showProgress": True,
    "excludeUsers": [
        "root@localhost", "mysql.sys@localhost", "mysql.session@localhost",
        "mysql.infoschema@localhost", "rdsadmin@localhost", "rdsrepladmin@%"
    ]
})' 2>&1 | tee /tmp/mysqlsh_resume.log
```

**Observed Throughput:** 1,278 chunks (294.74M rows, 116.70 GB raw data) across 191 tables loaded in **33 min 25 sec (~58.20 MB/s)**.

If you need a local administrative account on the DR host, create it under `SET SESSION sql_log_bin = 0;` so `@@GLOBAL.gtid_executed` remains an exact match with the primary dump.

## 4. Phase 4: Hardening and Direct GTID Cutover to Primary

Verify that `Innodb_redo_log_enabled` is `ON` and that `@@GLOBAL.gtid_executed` matches `/dr_seed/seed_full/@.json`. Next, update `/etc/mysql/mysql.conf.d/zz-dr-replica.cnf` to production DR values (keeping `innodb_tmpdir = /var/lib/mysql-files` in place) and restart MySQL:

* `read_only = ON`
* `super_read_only = ON`
* `innodb_buffer_pool_size = 8G`
* `max_connections = 400`
* `local_infile = OFF`

After `sudo systemctl restart mysql`, connect via the local socket and point GTID auto-positioning directly at the Outposts primary (`<PRIMARY_HOST>:3307`):

```sql
CHANGE REPLICATION SOURCE TO
  SOURCE_HOST          = '<PRIMARY_HOST>',
  SOURCE_PORT          = 3307,
  SOURCE_USER          = 'repl_user',
  SOURCE_PASSWORD      = '<REPL_PASSWORD>',
  SOURCE_SSL           = 1,
  SOURCE_AUTO_POSITION = 1,
  SOURCE_CONNECT_RETRY = 10,
  SOURCE_RETRY_COUNT   = 86400;

START REPLICA;

SET GLOBAL super_read_only = ON;
SHOW REPLICA STATUS\G
```

## 5. Troubleshooting Five Production Failures

Most of the time spent on this build wasn't on replication itself—it was working through OS and MySQL 8.4 edge cases on Ubuntu.



### The /tmp → AppArmor → datadir Detour (errno 28, errno 13, Error 1231)

During deferred secondary index builds on our largest transaction table, MySQL failed with `Error 1030 / errno 28 (No space left on device)`. The culprit was `/tmp`: it was a RAM-backed tmpfs capped at 7.7 GB, which filled up fast during concurrent merge-sorts. Our first instinct, pointing innodb_tmpdir at a custom directory (/var/lib/mysql_tmp), immediately hit errno 13 (Permission denied) because Ubuntu's AppArmor profile for mysqld blocks it. Pointing it at datadir isn't allowed either (Error 1231). What worked cleanly was `innodb_tmpdir = /var/lib/mysql-files`: it sits on the large root volume and is already whitelisted in `/etc/apparmor.d/usr.sbin.mysqld`.

### Redo Logging Crashes and Dirty Wipes (MY-013598)

An earlier load attempt crashed while InnoDB redo logging was disabled, leaving MySQL refusing to start with MY-013598 (data files potentially corrupt). Worse, a quick `rm -rf /var/lib/mysql/*` didn't give us a clean slate (leaving residual state behind while systemd stayed failed). We had to run systemctl reset-failed mysql, clear the entire directory properly with find `/var/lib/mysql -mindepth 1 -delete`, re-initialize MySQL, fix ownership, and leave redo logging ON from then on.

### Two Linux OOM Kills on a 15 GiB VM

Starting out with `innodb_buffer_pool_size = 10G` and `max_connections = 1000` pushed memory past physical RAM under load and triggered the Linux OOM killer on mysqld twice. Scaling back to 8G buffer pool and 400 max connections, plus adding `OOMScoreAdjust=-800` in `/etc/systemd/system/mysql.service.d/oom.conf`, stopped the kills.

### Empty Time Zone Tables on Fresh Ubuntu (Error 1298)

Fresh MySQL installs on Ubuntu ship with empty `mysql.time_zone_name` tables, which broke views and routines calling `SET time_zone = 'UTC'` during the DDL load. We populated them with `mysql_tzinfo_to_sql` wrapped in `SET sql_log_bin = 0;` (so we wouldn't generate local GTIDs), dropped the partial schemas without binlogging, and restarted the load with `"resetProgress": True`.

### EDR Killing curl on Slack Alerts

Once the lag watchdog was running, every Slack webhook call via `curl` died immediately with Killed—our endpoint security (EDR) policy blocks automated outbound `curl` calls. Switching the alert script to Python's built-in `urllib.request` delivered clean `HTTP 200 OK` responses with no extra dependencies.

## 6. Accurate Lag Monitoring and Emergency Failover Readiness


### Measuring True Commit-to-Apply Lag (Beyond Seconds_Behind_Source)

In MySQL 8.x with parallel replication workers, `Seconds_Behind_Source` can occasionally display a stale non-zero integer when workers finish draining relay logs and sit idle between primary writes. To eliminate false-positive lag alerts, our lightweight cron watchdog (`/usr/local/sbin/check_mysql_repl.sh`)
, running every minute via root crontab with mode 700 and socket authentication) queries `performance_schema.replication_applier_status_by_worker` for the exact commit-to-apply lag of the most recently applied transaction, persists state `(OK / WARN / CRIT)` with a 15-minute cooldown in `/var/tmp/mysql_repl_watchdog.state`, and sends deduplicated Slack alerts via Python `urllib.request`:


```sql
SELECT IFNULL((
  SELECT TIMESTAMPDIFF(SECOND,
    LAST_APPLIED_TRANSACTION_ORIGINAL_COMMIT_TIMESTAMP,
    LAST_APPLIED_TRANSACTION_END_APPLY_TIMESTAMP)
  FROM performance_schema.replication_applier_status_by_worker
  WHERE LAST_APPLIED_TRANSACTION != ''
  ORDER BY LAST_APPLIED_TRANSACTION_END_APPLY_TIMESTAMP DESC
  LIMIT 1
), 0) AS true_lag_seconds;
```
