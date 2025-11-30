import asyncio
import os

from agents import Agent
from composio import Composio
from composio_openai_agents import OpenAIAgentsProvider

COMPOSIO_API_KEY = os.getenv("COMPOSIO_API_KEY", "YOUR_API_KEY")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "YOUR_CHAT_ID")

composio = Composio(api_key=COMPOSIO_API_KEY, provider=OpenAIAgentsProvider())

gmail = composio.tools.gmail
notion = composio.tools.notion
telegram = composio.tools.telegram

# ----------------------------------------------------------
# Agent 1: ONLY picks a Notion search tool + query string
# ----------------------------------------------------------
notion_agent = Agent(
    name="notion_search_agent",
    instructions="""
        You must select exactly ONE of these tools:
        - notion.search_pages
        - notion.search_databases

        Your job:
        1. Inspect the email subject and body.
        2. Choose ONE search tool.
        3. Provide a query string based on the email content.

        Rules:
        - Do NOT attempt to draft a reply.
        - Do NOT call gmail or telegram.
    """,
    tools=[notion.search_pages, notion.search_databases],
)

# ----------------------------------------------------------
# Agent 2: Decides reply vs telegram AFTER seeing Notion data
# ----------------------------------------------------------
decision_agent = Agent(
    name="reply_or_notify_agent",
    instructions=f"""
        You receive:
        - Email sender, subject, body
        - Actual Notion search results (JSON)

        Your job:

        IF Notion results contain useful content:
            - Draft a clean, short reply
            - Call gmail.send_email with:
                to, subject, body

        IF Notion results are EMPTY:
            - Call telegram.send_message with:
                chat_id="{TELEGRAM_CHAT_ID}"
                text explaining manual reply needed

        Rules:
        - Exactly ONE final tool call.
        - No hallucinations.
        - No empty fields.
    """,
    tools=[gmail.send_email, telegram.send_message],
)


# ----------------------------------------------------------
# Fetch unread emails
# ----------------------------------------------------------
async def fetch_unread():
    res = await gmail.list_messages(labelIds=["INBOX", "UNREAD"])
    return res.messages or []


# ----------------------------------------------------------
# Process email
# ----------------------------------------------------------
async def process_email(msg):
    full = await gmail.get_message(id=msg.id)

    headers = {h.name: h.value for h in full.payload.headers}
    sender = headers.get("From")
    subject = headers.get("Subject")
    body = full.snippet or ""

    # -------------------------
    # STEP 1 — agent chooses NOTION SEARCH tool
    # -------------------------
    search_input = f"""
        Email Subject: {subject}
        Email Body: {body}
        Pick ONE Notion search tool and generate a query.
    """
    step1 = await notion_agent.run(search_input, allow_tools=True)

    search_calls = step1.get("tool_calls", [])

    if not search_calls:
        print("[ERROR] notion_agent returned no tool call")
        return

    # Execute selected Notion search
    search_call = search_calls[0]
    tool_name = search_call["name"]
    args = search_call["arguments"]
    query = args.get("query", "")

    if tool_name == "notion.search_pages":
        notion_results = await notion.search_pages(query=query)
    else:
        notion_results = await notion.search_databases(query=query)

    # -------------------------
    # STEP 2 — agent decides EMAIL vs TELEGRAM
    # -------------------------
    decision_input = f"""
        EMAIL_METADATA:
        From: {sender}
        Subject: {subject}

        EMAIL_BODY:
        {body}

        NOTION_RESULTS:
        {notion_results}
    """
    step2 = await decision_agent.run(decision_input, allow_tools=True)

    final_calls = step2.get("tool_calls", [])

    if not final_calls:
        print("[ERROR] decision_agent returned no tool call")
        return

    action = final_calls[0]
    name = action["name"]
    args = action["arguments"]

    if name == "gmail.send_email":
        await gmail.send_email(
            to=args["to"], subject=args["subject"], body=args["body"]
        )
        print(f"[EMAIL SENT] Reply sent to {sender}")

    elif name == "telegram.send_message":
        await telegram.send_message(
            chat_id=args.get("chat_id", TELEGRAM_CHAT_ID), text=args["text"]
        )
        print(f"[TELEGRAM] Manual reply requested for {sender}")

    # Mark email read
    await gmail.modify_message(msg.id, removeLabelIds=["UNREAD"])


# ----------------------------------------------------------
# Main loop
# ----------------------------------------------------------
async def main():
    while True:
        unread = await fetch_unread()
        if not unread:
            await asyncio.sleep(5)
            continue
        for msg in unread:
            await process_email(msg)


asyncio.run(main())
