"""
Trio Webhook Server

A FastAPI server that receives Trio webhook notifications and handles:
- Condition triggers (live_monitor_result)
- Job status updates (job_status)
- Auto-restart when jobs expire (10-minute limit)

Usage:
    pip install -r requirements.txt
    export TRIO_API_KEY="your_api_key"
    uvicorn server:app --host 0.0.0.0 --port 8000

Deploy to Railway, Vercel, Fly.io, or any hosting provider.
"""

import os
import httpx
from fastapi import FastAPI, Request, BackgroundTasks

app = FastAPI(title="Trio Webhook Server")

TRIO_API = "https://trio.machinefi.com/api"
API_KEY = os.environ.get("TRIO_API_KEY", "YOUR_API_KEY")

# Configure your monitoring
STREAM_URL = os.environ.get(
    "STREAM_URL",
    "https://www.youtube.com/watch?v=jfKfPfyJRdk"
)
CONDITION = os.environ.get(
    "CONDITION",
    "Is there a cat visible in the scene?"
)
WEBHOOK_HOST = os.environ.get("WEBHOOK_HOST", "http://localhost:8000")

# Track current job
current_job_id = None


async def start_live_monitor_job():
    """Start or restart the live monitor job."""
    global current_job_id

    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{TRIO_API}/live-monitor",
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "stream_url": STREAM_URL,
                "condition": CONDITION,
                "webhook_url": f"{WEBHOOK_HOST}/webhook",
                "interval_seconds": 10
            }
        )

        if response.status_code == 200:
            current_job_id = response.json()["job_id"]
            print(f"Started job: {current_job_id}")
        else:
            print(f"Failed to start job: {response.text}")


@app.on_event("startup")
async def startup():
    """Start monitoring on server startup."""
    await start_live_monitor_job()


@app.get("/")
async def root():
    """Health check."""
    return {
        "status": "ok",
        "current_job": current_job_id,
        "stream": STREAM_URL,
        "condition": CONDITION
    }


@app.post("/webhook")
async def webhook(request: Request, background_tasks: BackgroundTasks):
    """
    Handle Trio webhook notifications.

    Webhook types:
    - live_monitor_result: Condition was checked (may be triggered or not)
    - job_status: Job state changed (started, stopped, etc.)
    """
    payload = await request.json()
    event_type = payload.get("type")

    print(f"Received webhook: {event_type}")

    # Handle condition check results
    if event_type == "live_monitor_result":
        data = payload.get("data", {})
        triggered = data.get("triggered", False)
        explanation = data.get("explanation", "")

        if triggered:
            print(f"CONDITION TRIGGERED!")
            print(f"Explanation: {explanation}")

            # TODO: Add your notification logic here
            # - Send SMS via Twilio
            # - Post to Slack
            # - Send email
            # - Trigger another API

    # Handle job status updates
    elif event_type == "job_status":
        status = payload.get("status")
        details = payload.get("details", {})

        print(f"Job status: {status}")

        if status == "stopped":
            # Check if auto-stopped due to 10-minute limit
            if details.get("auto_stopped"):
                print("Job auto-stopped after 10 minutes, restarting...")
                background_tasks.add_task(start_live_monitor_job)
            else:
                print("Job was manually stopped")

    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
