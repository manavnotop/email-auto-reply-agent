# Auto Email Reply Agent

An intelligent email auto-responder that checks Notion documents for relevant information before replying. If no relevant information is found in Notion, it sends a Telegram notification to the user to reply manually.

## Features

- **Notion Integration**: Searches Notion documents for relevant information about how to reply to emails
- **Smart Reply**: Automatically drafts and sends email replies based on Notion content
- **Telegram Notifications**: Sends Telegram messages when manual intervention is needed
- **Gmail Integration**: Monitors Gmail inbox for unread emails and processes them automatically

## Setup

### 1. Install Dependencies

```bash
uv sync
```

### 2. Configure Environment Variables

Set the following environment variables:

```bash
export COMPOSIO_API_KEY="your_composio_api_key"
export TELEGRAM_CHAT_ID="your_telegram_chat_id"
```

Or create a `.env` file:

```
COMPOSIO_API_KEY=your_composio_api_key
TELEGRAM_CHAT_ID=your_telegram_chat_id
```

### 3. Connect Integrations in Composio

You need to connect the following integrations in your Composio account:

1. **Gmail**: Connect your Gmail account to read and send emails
2. **Notion**: Connect your Notion workspace and share the relevant documents with the integration
3. **Telegram**: Connect your Telegram bot (create one via BotFather if needed)

### 4. Get Your Telegram Chat ID

To get your Telegram chat ID:
1. Start a chat with your bot
2. Send a message to your bot
3. Visit: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
4. Find your chat ID in the response

## How It Works

1. **Email Monitoring**: The agent continuously monitors your Gmail inbox for unread emails
2. **Notion Search**: When an email is received, the agent searches your Notion documents for relevant information
3. **Smart Decision**:
   - If relevant information is found: The agent drafts and sends a professional reply based on the Notion content
   - If no relevant information is found: The agent sends a Telegram message notifying you to reply manually
4. **Email Marking**: Processed emails are marked as read

## Usage

Run the agent:

```bash
python main.py
```

The agent will run continuously, checking for new emails every 10 seconds.

## Requirements

- Python >= 3.13
- Composio account with API key
- Gmail account connected via Composio
- Notion workspace with documents shared with the integration
- Telegram bot token and chat ID

