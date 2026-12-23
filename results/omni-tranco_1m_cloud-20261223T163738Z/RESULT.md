# Cloud Result: omni-tranco_1m_cloud-20261223T163738Z

- status: **failed**
- finished: 2026-12-23T16:38:02+00:00
- duration: 3.72s
- files: 1

## Files
- `job.py` (3830 bytes)

## Log tail

```

[stderr]
Traceback (most recent call last):
  File "/home/runner/work/cloud-node-10/cloud-node-10/results/omni-tranco_1m_cloud-20261223T163738Z/job.py", line 72, in <module>
    "total_domains": sum(s["rows"] for s in shards), "at": datetime.datetime.now(datetime.timezone.utc).isoformat()}
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/cloud-node-10/cloud-node-10/results/omni-tranco_1m_cloud-20261223T163738Z/job.py", line 72, in <genexpr>
    "total_domains": sum(s["rows"] for s in shards), "at": datetime.datetime.now(datetime.timezone.utc).isoformat()}
                         ~^^^^^^^^
KeyError: 'rows'

```