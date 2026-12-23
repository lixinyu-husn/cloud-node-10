import os, json, datetime
out = os.environ["CLOUD_RESULT_DIR"]
info = {
    "runner": os.environ.get("GITHUB_ACTIONS"),
    "repo": os.environ.get("GITHUB_REPOSITORY"),
    "run_id": os.environ.get("GITHUB_RUN_ID"),
    "at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "note": "public unlimited-minute runner, task-driven, results mirrored locally",
}
with open(os.path.join(out, "NODE_PROOF.json"), "w", encoding="utf-8") as f:
    json.dump(info, f, indent=2, ensure_ascii=False)
lines = ["# Public Cloud Runner Proof", "",
         "- repo: " + str(info["repo"]),
         "- run_id: " + str(info["run_id"]),
         "- UTC: " + str(info["at"]),
         "- quota: GitHub public personal non-commercial standard runner, unlimited minutes",
         "- delivery: _receipt.json + artifacts pushed back and mirrored to local AI-Hub/cloud-results"]
with open(os.path.join(out, "PUBLIC_RUNNER_REPORT.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print(json.dumps(info))
