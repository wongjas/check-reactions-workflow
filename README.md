# Green Checkmark Reaction Checker

A Slack workflow step that checks the last 100 messages in a channel for green checkmark (✅) reactions and returns a list of messages that don't have them.

## Quick Start

### 1. Create Slack App
1. Go to [api.slack.com/apps/new](https://api.slack.com/apps/new) → **"From an app manifest"**
2. Choose your workspace
3. Paste the contents of `manifest.json` → **Create**
4. **Install to Workspace**

### 2. Get Tokens
- **Bot Token**: OAuth & Permissions → Copy `xoxb-...`
- **App Token**: Basic Information → App-Level Tokens → Generate with `connections:write` scope → Copy `xapp-...`

### 3. Run Locally
```bash
cd check-reactions-workflow
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export SLACK_BOT_TOKEN=xoxb-...
export SLACK_APP_TOKEN=xapp-...

python3 app.py
```

### 4. Use in Workflow Builder
1. Open **Workflow Builder** in Slack
2. Create workflow → Add trigger
3. Add step → Search **"Check for Green Checkmark"**
4. Select the channel to monitor
5. Add another step to send the output (e.g., "Send a message")
6. Publish!

## What It Does

- ✅ Checks last 100 messages in a channel
- ✅ Finds messages without ✅ reactions
- ✅ Includes bot messages, skips thread replies
- ✅ Returns formatted list with permalinks

**Example Output:**
```
https://example.slack.com/archives/C1234/p1234567890123456
https://example.slack.com/archives/C1234/p1234567891123456
https://example.slack.com/archives/C1234/p1234567892123456
```

When posted to Slack, these become clickable message links that jump directly to the original message.

## Use Cases

- **Action Items**: Mark completed tasks with ✅, track what's pending
- **Code Reviews**: Check which PRs need approval
- **Meeting Notes**: See which topics haven't been covered
- **Bug Tracking**: Monitor unfixed issues

## Configuration

**Input:**
- `channel_id` - Channel to check

**Output:**
- `message_count` - Number of messages without ✅
- `message_list` - Formatted string with details

**Permissions:**
- `channels:history` - Read messages
- `reactions:read` - Check reactions

## Customization

Edit `listeners/functions.py`:

```python
# Change message limit (line 20)
message_limit = 100  # Change to 50, 200, etc.

# Check different emoji (line 36)
checkmark_emoji = "white_check_mark"  # Change to "thumbsup", "eyes", etc.
```

## Testing
```bash
pytest tests/ -v  # Run tests
ruff check        # Lint
```

## Troubleshooting

**"Channel not found"**: Invite bot to channel: `/invite @Reaction Checker`

**"Missing scopes"**: Reinstall app from OAuth & Permissions

**Thread messages not checked**: This is intentional - only main channel messages are checked

## Tech Stack

- Python 3.9+
- Slack Bolt SDK
- Socket Mode (no public URL needed)
- Requires paid Slack workspace

---

Built from [bolt-python-custom-step-template](https://github.com/slack-samples/bolt-python-custom-step-template)
