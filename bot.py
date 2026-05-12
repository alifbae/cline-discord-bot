#!/usr/bin/env python3
"""
Cline Discord Bot - Chat with Cline CLI through Discord
"""

import discord
from discord.ext import commands
import subprocess
import os
import asyncio
import json
from datetime import datetime

# Bot configuration
DISCORD_TOKEN = os.getenv('DISCORD_BOT_TOKEN')
CLINE_PATH = os.getenv('CLINE_PATH', '/usr/local/bin/cline')
WORKING_DIR = os.getenv('WORKING_DIR', '/workspace')
DEFAULT_MODEL = os.getenv('DEFAULT_MODEL', 'claude-sonnet-4')
COMMAND_PREFIX = os.getenv('COMMAND_PREFIX', '!')
ALLOWED_USER_IDS = os.getenv('ALLOWED_USER_IDS', '')  # Comma-separated Discord user IDs

# Note: ANTHROPIC_API_KEY is optional - Cline will use its own configured credentials
# from the mounted ~/.cline directory if not provided

# Parse allowed users
allowed_users = set()
if ALLOWED_USER_IDS:
    allowed_users = set(int(uid.strip()) for uid in ALLOWED_USER_IDS.split(',') if uid.strip())

# Bot setup with intents
intents = discord.Intents.default()
intents.message_content = True
intents.messages = True

bot = commands.Bot(command_prefix=COMMAND_PREFIX, intents=intents, help_command=None)


def is_authorized(user_id: int) -> bool:
    """Check if user is authorized to use the bot"""
    if not allowed_users:  # If no users specified, allow all
        return True
    return user_id in allowed_users


async def run_cline(prompt: str, timeout: int = 300, yolo: bool = False) -> tuple[str, bool]:
    """
    Execute a Cline task and return the result
    Returns: (output, success)
    """
    try:
        # Build command
        cmd = [
            CLINE_PATH,
            '--json',
            '--act',
            '-c', WORKING_DIR,
            '-m', DEFAULT_MODEL,
            '--timeout', str(timeout),
        ]
        
        if yolo:
            cmd.append('--yolo')
        
        cmd.append(prompt)
        
        # Set up environment (Cline will use its own config from ~/.cline)
        env = os.environ.copy()
        
        # Run command
        process = await asyncio.create_subprocess_exec(
            *cmd,
            env=env,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=WORKING_DIR
        )
        
        try:
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=timeout + 10
            )
        except asyncio.TimeoutError:
            process.kill()
            return f"⏱️ Task timed out after {timeout} seconds", False
        
        output = stdout.decode('utf-8').strip()
        errors = stderr.decode('utf-8').strip()
        
        if process.returncode != 0:
            error_msg = f"⚠️ Task failed (exit code {process.returncode})\n"
            if errors:
                error_msg += f"```\n{errors[:1000]}\n```"
            return error_msg, False
        
        # Try to parse JSON output
        try:
            lines = [line for line in output.split('\n') if line.strip()]
            for line in reversed(lines):
                try:
                    data = json.loads(line)
                    if 'result' in data:
                        return data['result'], True
                    elif 'message' in data:
                        return data['message'], True
                except json.JSONDecodeError:
                    continue
        except Exception:
            pass
        
        # Return raw output if JSON parsing fails
        if output:
            return output, True
        return "✅ Task completed successfully", True
        
    except Exception as e:
        return f"❌ Error: {str(e)}", False


@bot.event
async def on_ready():
    """Bot startup event"""
    print(f'🤖 {bot.user} is now online!')
    print(f'📊 Connected to {len(bot.guilds)} server(s)')
    if allowed_users:
        print(f'🔒 Restricted to {len(allowed_users)} authorized user(s)')
    else:
        print('⚠️  WARNING: No user restrictions - anyone can use the bot!')
    
    # Set bot status
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.listening,
            name=f"{COMMAND_PREFIX}help | Cline AI"
        )
    )


@bot.event
async def on_message(message):
    """Handle incoming messages"""
    # Ignore bot's own messages
    if message.author == bot.user:
        return
    
    # Check authorization
    if not is_authorized(message.author.id):
        if message.content.startswith(COMMAND_PREFIX):
            await message.channel.send("❌ You are not authorized to use this bot.")
        return
    
    # Process commands
    await bot.process_commands(message)


@bot.command(name='help')
async def help_command(ctx):
    """Show help message"""
    embed = discord.Embed(
        title="🤖 Cline Discord Bot",
        description="Chat with Cline AI Assistant on your homelab server",
        color=discord.Color.blue()
    )
    
    embed.add_field(
        name=f"{COMMAND_PREFIX}ask <question>",
        value="Ask Cline to perform a task",
        inline=False
    )
    embed.add_field(
        name=f"{COMMAND_PREFIX}status",
        value="Get homelab system status",
        inline=False
    )
    embed.add_field(
        name=f"{COMMAND_PREFIX}yolo <task>",
        value="Run task in auto-approve mode (use carefully!)",
        inline=False
    )
    embed.add_field(
        name=f"{COMMAND_PREFIX}ping",
        value="Check if bot is responsive",
        inline=False
    )
    
    embed.set_footer(text="Powered by Cline CLI + Claude AI")
    
    await ctx.send(embed=embed)


@bot.command(name='ping')
async def ping_command(ctx):
    """Check bot latency"""
    latency = round(bot.latency * 1000)
    await ctx.send(f"🏓 Pong! Latency: {latency}ms")


@bot.command(name='ask')
async def ask_command(ctx, *, prompt: str):
    """Ask Cline to perform a task"""
    if not prompt:
        await ctx.send("❌ Please provide a task. Example: `!ask check disk usage`")
        return
    
    # Send thinking message
    thinking_msg = await ctx.send("🤔 Thinking...")
    
    try:
        # Run Cline
        result, success = await run_cline(prompt, timeout=300, yolo=False)
        
        # Split result into chunks if too long (Discord 2000 char limit)
        chunks = [result[i:i+1900] for i in range(0, len(result), 1900)]
        
        await thinking_msg.delete()
        
        for i, chunk in enumerate(chunks):
            if i == 0:
                emoji = "✅" if success else "⚠️"
                await ctx.send(f"{emoji} **Result:**\n```\n{chunk}\n```")
            else:
                await ctx.send(f"```\n{chunk}\n```")
                
    except Exception as e:
        await thinking_msg.delete()
        await ctx.send(f"❌ Error: {str(e)}")


@bot.command(name='yolo')
async def yolo_command(ctx, *, prompt: str):
    """Run task in auto-approve mode"""
    if not prompt:
        await ctx.send("❌ Please provide a task. Example: `!yolo show system info`")
        return
    
    # Confirm with user
    confirm_msg = await ctx.send(
        "⚠️ **YOLO Mode** will auto-approve all actions. Continue? React with ✅ to confirm."
    )
    await confirm_msg.add_reaction("✅")
    await confirm_msg.add_reaction("❌")
    
    def check(reaction, user):
        return user == ctx.author and str(reaction.emoji) in ["✅", "❌"]
    
    try:
        reaction, user = await bot.wait_for('reaction_add', timeout=30.0, check=check)
        
        if str(reaction.emoji) == "❌":
            await ctx.send("❌ Task cancelled.")
            return
        
        # Send thinking message
        thinking_msg = await ctx.send("🤔 Running in YOLO mode...")
        
        # Run Cline
        result, success = await run_cline(prompt, timeout=600, yolo=True)
        
        # Split result into chunks if too long
        chunks = [result[i:i+1900] for i in range(0, len(result), 1900)]
        
        await thinking_msg.delete()
        
        for i, chunk in enumerate(chunks):
            if i == 0:
                emoji = "✅" if success else "⚠️"
                await ctx.send(f"{emoji} **Result:**\n```\n{chunk}\n```")
            else:
                await ctx.send(f"```\n{chunk}\n```")
                
    except asyncio.TimeoutError:
        await ctx.send("❌ Confirmation timeout. Task cancelled.")
    except Exception as e:
        await ctx.send(f"❌ Error: {str(e)}")


@bot.command(name='status')
async def status_command(ctx):
    """Get system status"""
    thinking_msg = await ctx.send("📊 Checking system status...")
    
    try:
        # Get quick system info
        result, _ = await run_cline(
            "Show me a quick system status: disk usage, memory, and running docker containers",
            timeout=60,
            yolo=True
        )
        
        await thinking_msg.delete()
        
        # Split into chunks if needed
        chunks = [result[i:i+1900] for i in range(0, len(result), 1900)]
        for chunk in chunks:
            await ctx.send(f"```\n{chunk}\n```")
            
    except Exception as e:
        await thinking_msg.delete()
        await ctx.send(f"❌ Error: {str(e)}")


@bot.event
async def on_command_error(ctx, error):
    """Handle command errors"""
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f"❌ Missing argument. Use `{COMMAND_PREFIX}help` for usage.")
    elif isinstance(error, commands.CommandNotFound):
        await ctx.send(f"❌ Unknown command. Use `{COMMAND_PREFIX}help` for available commands.")
    else:
        await ctx.send(f"❌ An error occurred: {str(error)}")
        print(f"Error: {error}")


if __name__ == '__main__':
    if not DISCORD_TOKEN:
        print("❌ ERROR: DISCORD_BOT_TOKEN environment variable not set!")
        exit(1)
    
    print("🚀 Starting Cline Discord Bot...")
    print("ℹ️  Using Cline configuration from ~/.cline directory")
    bot.run(DISCORD_TOKEN)
