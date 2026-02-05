# Sales Intelligence Agent - Hackathon Plan

A persistent sales intelligence agent built on the Claude Agent SDK. Takes a prospect's LinkedIn link and name, gathers deep intelligence, and stays always-on to assist the sales team throughout the deal cycle.

## Architecture

```
Sales Team UI (Streamlit / React)
        |
        v
  FastAPI Server (always-on)
    /research    - deep prospect research
    /followup    - ask questions about a prospect
    /draft-email - generate personalized outreach
        |
        v
  Main Orchestrator Agent (claude-code-sdk)
        |
   -----+------------+
   |         |        |
   v         v        v
LinkedIn  Company   Outreach
Analyzer  Research  Generator
(subagent) (subagent) (subagent)
```

## Infra Requirements

**Hackathon (minimal):**
- Python 3.10+
- `ANTHROPIC_API_KEY` env var
- Run locally with `uvicorn`

**Production-lite (always-on for the team):**

| Component | What | Cost |
|-----------|------|------|
| Compute | Single small VM (Railway, Fly.io, Render) | ~$5-20/mo |
| Claude API | Pay-per-use | ~$0.05-0.50 per prospect |
| Storage | SQLite on disk | Free |
| Domain/HTTPS | Provided by PaaS | Free |

**What you do NOT need:** GPU, vector DB, Redis, Kubernetes, LangChain.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Set your API key
export ANTHROPIC_API_KEY=your-key

# Run the API server
uvicorn app.server:app --reload

# Or run a single prospect research
python -m app.research "https://linkedin.com/in/example" "Jane Smith"
```

## Project Structure

```
app/
  server.py          - FastAPI endpoints (/research, /followup, /draft-email)
  agent.py           - Core agent logic using claude-code-sdk
  subagents.py       - Subagent definitions (LinkedIn, Company, Outreach)
  mcp_tools.py       - Custom MCP tools for CRM/sales workflows
  models.py          - Request/response models
requirements.txt
```

## Key Design Decisions

1. **claude-code-sdk over raw API** - SDK handles tool orchestration, retries, and the agentic loop automatically
2. **Subagents for parallelism** - LinkedIn analysis and company research run concurrently via the `Task` tool
3. **Server-side research store** - Prior research is stored and injected into follow-up queries for session continuity
4. **`permission_mode="acceptEdits"`** - Agent runs autonomously without manual tool approval
5. **`max_turns=20`** - Safety limit to prevent runaway loops and control costs

## API Endpoints

### `POST /research`
```json
{
  "linkedin_url": "https://linkedin.com/in/jane-smith",
  "prospect_name": "Jane Smith"
}
```
Returns a comprehensive sales brief with background, company context, pain points, and outreach strategy.

### `POST /followup`
```json
{
  "prospect_name": "Jane Smith",
  "question": "What CRM tools does their company likely use?"
}
```
Answers follow-up questions using prior research context + new web lookups.

### `POST /draft-email`
```json
{
  "prospect_name": "Jane Smith"
}
```
Generates a personalized outreach email (<150 words) referencing specific prospect details.

## LinkedIn Caveat

`WebFetch` on LinkedIn URLs often gets blocked. Workarounds:
- Use a LinkedIn API integration (requires LinkedIn developer account)
- Have the user paste profile text directly
- Use web search to find public profile information indirectly
