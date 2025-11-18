# GitHub Codespaces Configuration

This directory contains the configuration files needed to run this project in GitHub Codespaces.

## What's Included

- **devcontainer.json**: Main configuration file that:
  - Uses Python 3.9 base image
  - Installs required VS Code extensions (Python, Ruff, Pylance)
  - Automatically installs dependencies from `requirements.txt`
  - Configures Python linting and formatting

## Getting Started in Codespaces

1. **Open in Codespaces**: Click the green "Code" button on GitHub → "Codespaces" tab → "Create codespace on main"

2. **Wait for setup**: The container will build automatically (takes 1-2 minutes first time)

3. **Set environment variables**:
   ```bash
   export SLACK_BOT_TOKEN=xoxb-your-token-here
   export SLACK_APP_TOKEN=xapp-your-token-here
   ```

4. **Run the app**:
   ```bash
   python3 app.py
   ```

## Environment Variables

You'll need to set these environment variables in your Codespace:

- `SLACK_BOT_TOKEN` - Your Slack bot token (starts with `xoxb-`)
- `SLACK_APP_TOKEN` - Your Slack app token (starts with `xapp-`)

### Option 1: Set in terminal (temporary)
```bash
export SLACK_BOT_TOKEN=xoxb-...
export SLACK_APP_TOKEN=xapp-...
```

### Option 2: Create .env file (recommended)
```bash
echo "SLACK_BOT_TOKEN=xoxb-..." >> .env
echo "SLACK_APP_TOKEN=xapp-..." >> .env
```

Then load it:
```bash
set -a; source .env; set +a
```

### Option 3: Use Codespaces Secrets (most secure)
1. Go to your GitHub Settings → Codespaces → Secrets
2. Add `SLACK_BOT_TOKEN` and `SLACK_APP_TOKEN`
3. Grant access to your repository
4. These will be available automatically in new codespaces

## Testing

```bash
# Run tests
pytest tests/ -v

# Run linter
ruff check

# Format code
ruff format
```

## Notes

- The container uses Python 3.9 (matching the requirements)
- Dependencies are installed automatically on container creation
- VS Code extensions for Python development are pre-installed
- The workspace is at `/workspaces/check-reactions-workflow`

