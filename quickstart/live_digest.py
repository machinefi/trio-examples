"""
Trio API - Stream Summarization

This example shows how to generate a narrative summary of what's
happening on a live stream over a time window.

Usage:
    export TRIO_API_KEY="your_api_key"
    python live_digest.py

The API captures frames at intervals and generates a cohesive
summary of the activity.
"""

import os
import requests

TRIO_API = "https://trio.machinefi.com/api"
API_KEY = os.environ.get("TRIO_API_KEY", "YOUR_API_KEY")

# Example: Summarize activity on a traffic cam
STREAM_URL = "https://www.youtube.com/watch?v=jfKfPfyJRdk"


def start_live_digest(
    stream_url: str,
    window_minutes: int = 5,
    capture_interval_seconds: int = 30,
    webhook_url: str = None
) -> dict:
    """
    Start a summarization job on a live stream.

    Args:
        stream_url: YouTube Live URL to summarize
        window_minutes: Duration of summary window (1-60)
        capture_interval_seconds: How often to capture frames (10-300)
        webhook_url: Optional URL to receive the summary

    Returns:
        API response with job_id
    """
    payload = {
        "stream_url": stream_url,
        "window_minutes": window_minutes,
        "capture_interval_seconds": capture_interval_seconds
    }

    if webhook_url:
        payload["webhook_url"] = webhook_url

    response = requests.post(
        f"{TRIO_API}/live-digest",
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        },
        json=payload
    )
    response.raise_for_status()
    return response.json()


def get_job_status(job_id: str) -> dict:
    """Check the status of a job."""
    response = requests.get(
        f"{TRIO_API}/jobs/{job_id}",
        headers={"Authorization": f"Bearer {API_KEY}"}
    )
    response.raise_for_status()
    return response.json()


if __name__ == "__main__":
    print(f"Starting stream digest...")
    print(f"Stream: {STREAM_URL}")
    print(f"Window: 5 minutes")
    print(f"Capture interval: 30 seconds")
    print()

    result = start_live_digest(
        stream_url=STREAM_URL,
        window_minutes=5,
        capture_interval_seconds=30
    )

    print(f"Job started: {result['job_id']}")
    print()
    print("The job will capture frames every 30 seconds for 5 minutes,")
    print("then generate a narrative summary of what happened.")
    print()
    print(f"Check status: GET {TRIO_API}/jobs/{result['job_id']}")
