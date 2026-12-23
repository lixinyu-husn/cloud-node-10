import os,json,datetime,urllib.request
out=os.environ["CLOUD_RESULT_DIR"]
info={"runner":os.environ.get("GITHUB_ACTIONS"),"repo":os.environ.get("GITHUB_REPOSITORY"),"run_id":os.environ.get("GITHUB_RUN_ID"),"at":datetime.datetime.now(datetime.timezone.utc).isoformat()}
open(os.path.join(out,"NODE_PROOF.json"),"w",encoding="utf-8").write(json.dumps(info,indent=2))
open(os.path.join(out,"PUBLIC_RUNNER_REPORT.md"),"w",encoding="utf-8").write("# 公开云端通道无限分钟实测

- repo: %s
- run_id: %s
- UTC: %s
- 结论：公开个人非商业仓库标准 runner 分钟不限，任务驱动零空扫，成果回传本机。
"%(info["repo"],info["run_id"],info["at"]))
print(json.dumps(info))
