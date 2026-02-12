# Trio MCP Integration

Use Trio with AI agents via the [Model Context Protocol (MCP)](https://modelcontextprotocol.io/).

## Overview

Trio exposes its functionality as MCP tools, allowing AI agents like Claude and GPT to interact with live streams programmatically.

```
MCP Endpoint: https://trio.machinefi.com/mcp/
```

## Available Tools

| Tool | Description |
|------|-------------|
| `check_once` | One-shot condition check on a live stream |
| `live_monitor` | Continuous monitoring with real-time results |
| `live_digest` | Generate periodic summaries of stream content |
| `list_jobs` | List all active and recent jobs |
| `get_job_status` | Check the status of a running job |
| `cancel_job` | Cancel a running job |

## Claude Desktop

Add to `~/.config/claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "trio": {
      "command": "npx",
      "args": [
        "mcp-remote",
        "--header",
        "Authorization: Bearer YOUR_API_KEY",
        "https://trio.machinefi.com/mcp"
      ]
    }
  }
}
```

## Claude Code

Add to `~/.claude/settings.json`:

```json
{
  "mcpServers": {
    "trio": {
      "command": "npx",
      "args": [
        "mcp-remote",
        "--header",
        "Authorization: Bearer YOUR_API_KEY",
        "https://trio.machinefi.com/mcp"
      ]
    }
  }
}
```

## Example Prompts

Once configured, you can ask Claude:

- "Check if it's raining on this webcam: [YouTube Live URL]"
- "Watch this traffic cam and alert me when there's an accident"
- "Summarize what's been happening on this stream for the last 5 minutes"
- "What monitoring jobs are currently running?"

## Python SDK

```python
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

API_KEY = "your_api_key_here"

async def main():
    headers = {"Authorization": f"Bearer {API_KEY}"}

    async with streamablehttp_client(
        "https://trio.machinefi.com/mcp/",
        headers=headers
    ) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # List available tools
            tools = await session.list_tools()
            print([t.name for t in tools.tools])

            # Check a condition
            result = await session.call_tool(
                "check_once",
                arguments={
                    "stream_url": "https://youtube.com/watch?v=LIVE_ID",
                    "condition": "Are there people visible?"
                }
            )
            print(result.content[0].text)
```

## More Information

- [Full MCP Documentation](https://docs.machinefi.com/api-reference/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
