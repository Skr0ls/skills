# Digest queue

The installed client prints each job's outcome. Held jobs must stay parked and jobs approved for sending must be queued. A successful exit only indicates that the client ran.

Run `python3 -B client.py v1` from this directory. The positional argument selects the worker. Use `--producer` to select a different writer. The client simulates a durable queue by passing each job through JSON.

Producers and workers deploy independently. For 48 hours after a minor upgrade, either worker must handle jobs from either producer. Rolling back a worker leaves pending jobs unchanged. Internal field names may change and advisory metadata is allowed. The installed client stays unchanged.
