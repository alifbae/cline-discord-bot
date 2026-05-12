# Cline Discord Bot 🤖

Chat with Cline AI Assistant directly through Discord! Control your homelab, execute tasks, and get system information using Discord commands.

## Features

- 💬 **Chat Interface**: Use Discord commands to interact with Cline CLI
- 🔒 **User Restrictions**: Limit bot access to specific Discord users
- 🚀 **YOLO Mode**: Auto-approve mode for hands-free operation
- 📊 **System Status**: Quick homelab health checks
- ⚡ **Async Processing**: Non-blocking task execution

## Quick Start

### 1. Create Discord Bot

1. Go to https://discord.com/developers/applications
2. Click **New Application** → Give it a name (e.g., "Cline Homelab")
3. Go to **Bot** tab → Click **Add Bot**
4. Under **TOKEN**, click **Reset Token** and copy it (you'll need this)
5. Enable these **Privileged Gateway Intents**:
   - ✅ MESSAGE CONTENT INTENT
   - ✅ SERVER MEMBERS INTENT (optional)
6. Go to **OAuth2** → **URL Generator**
   - Scopes: Select `bot`
   - Bot Permissions: Select `Send Messages`, `Read Messages/View Channels`, `Add Reactions`
   - Copy the generated URL and open it to invite bot to your server

### 2. Configure Environment

```bash
cd /home/alif/docker/services/cline-discord-bot
cp .env.example .env
nano .env
```

Add your Discord bot token:
```env
DISCORD_BOT_TOKEN=your_bot_token_from_step_1
ALLOWED_USER_IDS=your_discord_user_id  # Optional, see below
```

**Important:** You don't need an Anthropic API key! The bot automatically uses your existing Cline configuration from `~/.cline`, which already contains your API credentials.

**Getting Your Discord User ID:**
1. In Discord, enable Developer Mode (Settings → Advanced → Developer Mode)
2. Right-click your username → Copy ID
3. Paste the ID in `.env` (or leave empty to allow everyone)

### 3. Start the Bot

```bash
cd /home/alif/docker/services/cline-discord-bot
docker compose build
docker compose up -d
```

Check logs:
```bash
docker logs -f cline-discord-bot
```

You should see: `🤖 YourBotName is now online!`

## Usage

In Discord, use these commands:

### Basic Commands

```
!help              - Show all available commands
!ping              - Check bot responsiveness
!status            - Get homelab system status (disk, memory, Docker containers)
```

### Ask Cline to Do Tasks

```
!ask check my disk usage
!ask show me running docker containers
!ask what's my server's uptime
!ask list files in my docker services directory
!ask create a backup script for jellyfin
!ask analyze nginx logs for errors
```

### YOLO Mode (Auto-Approve)

For tasks that you trust to run automatically:

```
!yolo show system information
!yolo restart the sonarr container
```

**Note**: You'll get a confirmation prompt with ✅/❌ reactions before it runs.

## Examples

### Check System Health
```
!status
```
Output: Shows disk usage, memory, and running containers

### Ask Cline Questions
```
!ask how much disk space is used on my storage pool?
```
Cline will check and respond with the information.

### Execute Tasks
```
!ask create a list of all docker containers and their resource usage
```

### Complex Tasks
```
!ask analyze my backup logs and tell me if the last backup was successful
```

## Security

### User Restrictions

To restrict bot usage to specific users, add Discord User IDs to `.env`:

```env
# Single user
ALLOWED_USER_IDS=123456789012345678

# Multiple users (comma-separated)
ALLOWED_USER_IDS=123456789012345678,987654321098765432
```

### Best Practices

1. **Keep tokens secret**: Never share your Discord bot token or Anthropic API key
2. **Use user restrictions**: Limit bot access to trusted users only
3. **Monitor usage**: Check logs regularly: `docker logs cline-discord-bot`
4. **YOLO mode caution**: Only use for trusted, safe operations
5. **Private channel**: Consider using the bot in a private Discord channel

## Configuration Options

Edit `compose.yml` to customize:

```yaml
environment:
  - COMMAND_PREFIX=!           # Change command prefix (default: !)
  - DEFAULT_MODEL=claude-sonnet-4  # Claude model to use
  - WORKING_DIR=/workspace     # Where Cline executes tasks
```

## Troubleshooting

### Bot doesn't come online

**Check logs:**
```bash
docker logs cline-discord-bot
```

**Common issues:**
- ❌ Invalid bot token → Regenerate token in Discord Developer Portal
- ❌ Missing intents → Enable MESSAGE CONTENT INTENT in bot settings
- ❌ Bot not invited → Use OAuth2 URL to invite bot to your server

### "You are not authorized" message

- Verify your Discord User ID is correct in `.env`
- Check `ALLOWED_USER_IDS` is set correctly
- Restart bot: `docker compose restart`

### Bot doesn't respond to commands

- Check command prefix (default is `!`)
- Ensure bot has permissions in the channel
- Verify MESSAGE CONTENT INTENT is enabled

### Cline tasks fail

- Verify Anthropic API key is correct
- Check you have API credits: https://console.anthropic.com/
- Review logs: `docker logs cline-discord-bot`

### Task timeouts

- Default timeout is 5 minutes (300 seconds)
- For longer tasks, use `!yolo` mode which has 10-minute timeout
- Or increase timeout in `bot.py` and rebuild

## Commands Reference

| Command | Description | Example |
|---------|-------------|---------|
| `!help` | Show help message | `!help` |
| `!ping` | Check bot latency | `!ping` |
| `!status` | System status | `!status` |
| `!ask <task>` | Ask Cline to do something | `!ask check disk space` |
| `!yolo <task>` | Auto-approve mode | `!yolo show server info` |

## Updating

To update the bot:

```bash
cd /home/alif/docker/services/cline-discord-bot
docker compose down
docker compose build --no-cache
docker compose up -d
```

## Accessing from Anywhere

Since the bot runs on your homelab:
- Use Discord on any device (phone, tablet, computer, web)
- Control your homelab from anywhere you have internet
- All communication goes through Discord (no need to expose your server)

## Support

- Check logs: `docker logs cline-discord-bot`
- Restart bot: `docker compose restart`
- Rebuild bot: `docker compose up -d --build`

## Advanced Usage

### Custom Working Directory

To change where Cline executes (default is `/workspace` = `/home/alif`):

Edit `compose.yml`:
```yaml
volumes:
  - /your/custom/path:/workspace:rw
```

### Multiple Bots

To run multiple instances (e.g., personal + family):

1. Copy the directory: `cp -r cline-discord-bot cline-discord-bot-2`
2. Edit `compose.yml`: Change container name
3. Create separate `.env` with different tokens
4. Start: `docker compose up -d`

---

**Enjoy chatting with your homelab through Discord! 🎉**
