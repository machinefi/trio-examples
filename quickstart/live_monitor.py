"""
Trio API - Continuous Live Monitoring

This example shows how to monitor a YouTube Live stream continuously.
The API checks your condition at regular intervals and sends a webhook
when the condition is detected.

Usage:
    export TRIO_API_KEY="your_api_key"
    python live_monitor.py

Note:
    Jobs auto-stop after 10 minutes. For continuous monitoring,
    implement auto-restart in your webhook handler (see webhook-server/).
"""

import os
import requests

TRIO_API = "https://trio.machinefi.com/api"
API_KEY = os.environ.get("TRIO_API_KEY", "YOUR_API_KEY")

# Example: Monitor for a cat appearing on the lofi girl stream
STREAM_URL = "https://www.youtube.com/watch?v=jfKfPfyJRdk"
CONDITION = "Is there a cat visible in the scene?"

# Get a free test webhook at https://webhook.site (no signup required)
WEBHOOK_URL = os.environ.get("WEBHOOK_URL", "https://webhook.site/YOUR-ID")


def start_live_monitor(
    stream_url: str,
    condition: str,
    webhook_url: str,
    interval_seconds: int = 10
) -> dict:
    """
    Start continuous monitoring of a live stream.

    Args:
        stream_url: YouTube Live URL to monitor
        condition: Yes/no question about what to detect
        webhook_url: URL to receive notifications
        interval_seconds: How often to check (5-300)

    Returns:
        API response with job_id
    """
    response = requests.post(
        f"{TRIO_API}/live-monitor",
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "stream_url": stream_url,
            "condition": condition,
            "webhook_url": webhook_url,
            "interval_seconds": interval_seconds
        }
    )
    response.raise_for_status()
    return response.json()


def list_jobs() -> dict:
    """List all active jobs."""
    response = requests.get(
        f"{TRIO_API}/jobs",
        headers={"Authorization": f"Bearer {API_KEY}"}
    )
    response.raise_for_status()
    return response.json()


def cancel_job(job_id: str) -> dict:
    """Cancel a running job."""
    response = requests.delete(
        f"{TRIO_API}/jobs/{job_id}",
        headers={"Authorization": f"Bearer {API_KEY}"}
    )
    response.raise_for_status()
    return response.json()


if __name__ == "__main__":
    print(f"Starting live monitor...")
    print(f"Condition: {CONDITION}")
    print(f"Stream: {STREAM_URL}")
    print(f"Webhook: {WEBHOOK_URL}")
    print()

    result = start_live_monitor(
        stream_url=STREAM_URL,
        condition=CONDITION,
        webhook_url=WEBHOOK_URL,
        interval_seconds=10
    )

    print(f"Job started: {result['job_id']}")
    print()
    print("The job will check every 10 seconds and send a webhook when")
    print("the condition is detected. Jobs auto-stop after 10 minutes.")
    print()
    print("View your webhooks at your webhook.site URL")
