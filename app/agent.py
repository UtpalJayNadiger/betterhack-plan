"""Core agent logic using claude-code-sdk."""

import asyncio
from claude_code_sdk import query, ClaudeCodeOptions, AssistantMessage, TextBlock


SYSTEM_PROMPT = """You are an elite sales intelligence agent for a B2B SaaS company.

Your expertise:
1. Deep LinkedIn profile analysis
2. Company research and market intelligence
3. Decision-maker identification
4. Pain point analysis
5. Sales strategy recommendations

For each prospect, provide:
- Executive summary (2-3 sentences)
- Current role and responsibilities
- Company context (size, industry, funding, recent news)
- Career trajectory insights
- Likely challenges and pain points
- Top 3 reasons they might be interested in our solution
- Recommended outreach approach
- Key talking points

Always cite sources and be specific with dates and facts."""


def _agent_options(tools: list[str] | None = None, max_turns: int = 20) -> ClaudeCodeOptions:
    return ClaudeCodeOptions(
        allowed_tools=tools or ["WebSearch", "WebFetch", "Read", "Write"],
        permission_mode="acceptEdits",
        max_turns=max_turns,
        system_prompt=SYSTEM_PROMPT,
    )


async def _collect_text(prompt: str, options: ClaudeCodeOptions) -> str:
    """Run agent query and collect all text output."""
    result = ""
    async for message in query(prompt=prompt, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    result += block.text
    return result


async def research_prospect(linkedin_url: str, prospect_name: str) -> str:
    """Research a prospect and return a sales brief."""
    options = _agent_options(
        tools=["WebSearch", "WebFetch", "Read", "Write", "Task"],
        max_turns=20,
    )

    prompt = f"""Research this prospect thoroughly:

Name: {prospect_name}
LinkedIn Profile: {linkedin_url}

Provide comprehensive sales intelligence including:
1. Professional background and career trajectory
2. Current role responsibilities and likely challenges
3. Company overview (size, funding, industry, recent news)
4. Decision-making authority and influence
5. Likely pain points based on role and company
6. Our solution fit (top 3 benefits for them)
7. Recommended outreach strategy
8. Best time and channel to reach out

Use subagents (Task tool) to research LinkedIn profile and company info in parallel.
Focus on actionable insights that will help our sales team close the deal."""

    return await _collect_text(prompt, options)


async def follow_up(prospect_name: str, prior_research: str, question: str) -> str:
    """Answer a follow-up question about a previously researched prospect."""
    options = _agent_options(
        tools=["WebSearch", "WebFetch"],
        max_turns=10,
    )

    prompt = f"""Prior research on {prospect_name}:
{prior_research}

Sales team question: {question}

Answer based on prior research and do new web lookups if needed.
Be specific and actionable."""

    return await _collect_text(prompt, options)


async def draft_outreach_email(prospect_name: str, prior_research: str) -> str:
    """Generate a personalized outreach email."""
    options = _agent_options(tools=[], max_turns=5)

    prompt = f"""Based on this research on {prospect_name}:
{prior_research}

Draft a personalized outreach email that:
1. References specific details about their role/company (shows you did research)
2. Connects their likely challenges to our solution
3. Includes a specific, valuable next step (not just "let's sync")
4. Subject line under 50 characters
5. Body under 150 words

Format as:
Subject: [subject]

[email body]"""

    return await _collect_text(prompt, options)


# CLI entry point for quick single-prospect research
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 3:
        print("Usage: python -m app.agent <linkedin_url> <prospect_name>")
        sys.exit(1)

    url = sys.argv[1]
    name = " ".join(sys.argv[2:])

    print(f"Researching {name}...\n")
    result = asyncio.run(research_prospect(url, name))
    print(result)
