#!/usr/bin/env python3
"""Decide what to do with an MR's stage deploy job.

Usage: deploy_action.py --jobs jobs.json --job-name NAME --pipeline-sha S --head-sha H
  jobs.json is the output of `glab api projects/<p>/pipelines/<id>/jobs`.
  Prints "<action> <job_id or ->"; action is play | retry | leave | wait | ask | missing.
"""
import argparse
import json

STARTED = {"created", "pending", "running", "preparing", "waiting_for_resource", "scheduled"}


def decide(job_status: str | None, pipeline_sha: str | None, head_sha: str) -> str:
    if job_status is None:
        return "missing"
    if pipeline_sha != head_sha:
        return "ask"  # the pipeline is not on the MR head: playing it would put old code on stage
    if job_status == "manual":
        return "play"
    if job_status in ("failed", "canceled"):
        return "retry"
    if job_status in STARTED:
        return "leave"
    if job_status == "canceling":
        return "wait"
    if job_status == "success":
        return "leave"
    return "ask"


def pick_job(jobs: list[dict], name: str) -> dict | None:
    """Return the newest job with this name (a retried job has a higher id), or None."""
    matching = [job for job in jobs if job.get("name") == name]
    return max(matching, key=lambda job: job.get("id", 0)) if matching else None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--jobs", required=True)
    parser.add_argument("--job-name", required=True)
    parser.add_argument("--pipeline-sha", default=None)
    parser.add_argument("--head-sha", required=True)
    args = parser.parse_args()
    with open(args.jobs, encoding="utf-8") as f:
        job = pick_job(json.load(f), args.job_name)
    action = decide(job.get("status") if job else None, args.pipeline_sha, args.head_sha)
    print(f"{action} {job['id'] if job else '-'}")


if __name__ == "__main__":
    main()
