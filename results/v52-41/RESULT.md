# Cloud Result: v52-41

- status: **failed**
- finished: 2026-12-30T03:32:04+00:00
- duration: 0.06s
- files: 1

## Files
- `job.py` (10903 bytes)

## Log tail

```

[stderr]
Traceback (most recent call last):
  File "/home/runner/work/cloud-node-10/cloud-node-10/results/v52-41/job.py", line 199, in <module>
    SPEC = {"domain": "software_chocolatey", "category": "software", "base": "https://community.chocolatey.org/api/v2/Search()?$filter=IsLatestVersion&$top=100", "kind": "xml_entry", "path": "", "regex": "", "fields": {}, "queries": ["chocolatey"], "pages": 1, "cloud": true, "bot": false, "prefix": "", "opts": {}, "note": "v51 403，云端 OData Atom"}
                                                                                                                                                                                                                                                                              ^^^^
NameError: name 'true' is not defined. Did you mean: 'True'?

```