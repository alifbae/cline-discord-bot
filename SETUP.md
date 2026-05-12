# 🚀 Quick Setup Guide - 5 Minutes to Discord + Cline

## What You'll Get

Chat with Cline AI through Discord on any device:
- 📱 Control your homelab from your phone
- 💻 Execute tasks from anywhere
- 🔒 Secure with user restrictions
- 🤖 Full Cline CLI power through Discord commands

## Setup Steps

### 1. Create Discord Bot (2 minutes)

**A. Create Application**
1. Visit: https://discord.com/developers/applications
2. Click **New Application**
3. Name it: "Cline Homelab" (or whatever you like)

**B. Get Bot Token**
1. Go to **Bot** tab
2. Click **Add Bot** → Confirm
3. Click **Reset Token** → Copy and save this token! 🔑
4. Enable **MESSAGE CONTENT INTENT** (under Privileged Gateway Intents)

**C. Invite Bot to Your Server**
1. Go to **OAuth2** → **URL Generator**
2. Select Scopes: ✅ `bot`
3. Select Bot Permissions:
   - ✅ Send Messages
   - ✅ Read Messages/View Channels
   - ✅ Add Reactions
4. Copy the generated URL
5. Open URL in browser → Select your Discord server → Authorize

### 2. Configure Bot (1 minute)

```bash
cd /home/alif/docker/services/cline-discord-bot
cp .env.example .env
nano .env
```

Paste your Discord bot token:
```env
DISCORD_BOT_TOKEN=paste_your_discord_token_here
ALLOWED_USER_IDS=  # Leave empty for now, or add your Discord User ID
```

**Note:** You don't need to set an Anthropic API key! The bot uses your existing Cline configuration from `~/.cline`, which already has your API credentials.

Save and exit (Ctrl+X, Y, Enter)

### 3. Launch Bot (1 minute)

```bash
cd /home/alif/docker/services/cline-discord-bot
docker compose build
docker compose up -d
```

Watch it start:
```bash
docker logs -f cline-discord-bot
```

You should see: `🤖 YourBotName is now online!`

Press Ctrl+C to exit logs.

## Test It Out!

Go to Discord and try:

```
!help
!ping
!status
!ask what docker containers are running?
```

## 🎯 Example Commands

```
!ask check my disk usage
!ask list all docker services
!ask show me system memory usage
!ask what's my server uptime?
!ask create a monitoring script
!yolo show system info
```

## 🔒 Security Setup (Optional but Recommended)

To restrict bot to only you:

1. In Discord: Settings → Advanced → Enable **Developer Mode**
2. Right-click your username → **Copy ID**
3. Edit `.env`:
   ```bash
   nano .env
   ```
4. Add your ID:
   ```env
   ALLOWED_USER_IDS=your_copied_id_here
   ```
5. Restart bot:
   ```bash
   docker compose restart
   ```

## Troubleshooting

**Bot offline?**
```bash
docker logs cline-discord-bot
```

**Common fixes:**
- Wrong token? Check Discord Developer Portal
- Missing intents? Enable MESSAGE CONTENT INTENT
- Bot not responding? Verify command prefix is `!`

**Restart bot:**
```bash
cd /home/alif/docker/services/cline-discord-bot
docker compose restart
```

## What's Next?

- Add bot to your phone Discord app
- Create a private channel for bot commands
- Try complex tasks like analyzing logs or creating scripts
- Use `!yolo` mode for trusted automated tasks

---

**Full documentation:** See `README.md` in this directory

**Need help?** Check bot logs: `docker logs cline-discord-bot`
