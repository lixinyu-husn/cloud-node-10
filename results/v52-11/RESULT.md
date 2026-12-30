# Cloud Result: v52-11

- status: **failed**
- finished: 2026-12-30T03:30:37+00:00
- duration: 0.06s
- files: 1

## Files
- `job.py` (10961 bytes)

## Log tail

```

[stderr]
Traceback (most recent call last):
  File "/home/runner/work/cloud-node-10/cloud-node-10/results/v52-11/job.py", line 199, in <module>
    SPEC = {"domain": "knowledge_wikimedia_pageviews", "category": "text", "base": "https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia/all-access/2026/12/{d}", "kind": "json_path", "path": "items", "regex": {"id": "article", "title": "article", "summary": "views", "url": "article"}, "fields": {}, "queries": ["28"], "pages": 1, "cloud": true, "bot": true, "prefix": "", "opts": {}, "note": ""}
                                                                                                                                                                                                                                                                                                                                                                    ^^^^
NameError: name 'true' is not defined. Did you mean: 'True'?

```