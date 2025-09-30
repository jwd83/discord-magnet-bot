# DABU - Discord Alldebrid Bot with UV

A modern Discord bot built with Python's `uv` ecosystem that automatically processes magnet links using the Alldebrid API. When users post magnet links, the bot will:

1. Upload the magnet to Alldebrid
2. Check if it's cached (instant) or needs downloading  
3. Download files to a local `downloads/` folder
4. Notify users when downloads complete

## Features

- 🔗 **Automatic Detection**: Detects magnet links in Discord messages
- ⚡ **Instant Downloads**: Uses Alldebrid's cached torrents when available
- 📥 **Background Downloads**: Downloads large files with chunked streaming
- 📱 **User Notifications**: Pings users when downloads complete
- 📝 **Comprehensive Logging**: Console and file logging for all operations
- 🛡️ **Error Handling**: Robust error handling and user feedback
- 🚀 **Modern Python**: Built with `uv` for fast, reliable dependency management

## Prerequisites

1. **Python 3.8+** installed on your system
2. **uv** installed - [Install UV](https://docs.astral.sh/uv/getting-started/installation/)
3. **Discord Bot Token** - [Create a Discord Application](https://discord.com/developers/applications)
4. **Alldebrid API Key** - Get from [Alldebrid API Settings](https://alldebrid.com/apikeys)

## Quick Start with UV

### 1. Install UV (if not already installed)

**Windows (PowerShell):**
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**macOS/Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Clone and Setup Project

```bash
# Navigate to the project directory
cd discord-magnet-bot

# Install dependencies with uv
uv sync
```

### 3. Configure Your Tokens

Edit `src/dabu/main.py` and replace the placeholder values:

```python
# Configuration - Replace with your actual tokens
DISCORD_BOT_TOKEN = 'YOUR_DISCORD_BOT_TOKEN_HERE'  # Replace with your Discord bot token
ALLDEBRID_API_KEY = 'YOUR_ALLDEBRID_API_KEY_HERE'  # Replace with your Alldebrid API key
```

### 4. Run the Bot

```bash
# Run with uv
uv run dabu

# Or activate the virtual environment and run directly
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
python -m dabu.main
```

## Setup Instructions

### Discord Bot Setup

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click "New Application" and give it a name
3. Go to the "Bot" section
4. Click "Add Bot" 
5. Copy the bot token and paste it into `DISCORD_BOT_TOKEN`
6. Under "Privileged Gateway Intents", enable "Message Content Intent"

### Invite Bot to Your Server

1. In Discord Developer Portal, go to "OAuth2" > "URL Generator"
2. Select scopes: `bot`
3. Select bot permissions: 
   - `Send Messages`
   - `Read Messages`
   - `Add Reactions`
   - `Use Slash Commands`
4. Copy the generated URL and open it to invite the bot

### Get Alldebrid API Key

1. Log into [Alldebrid](https://alldebrid.com)
2. Go to [API Keys page](https://alldebrid.com/apikeys)
3. Generate a new API key
4. Copy it and paste into `ALLDEBRID_API_KEY`

## Usage

### Automatic Processing
Simply paste a magnet link in any channel where the bot has access:

```
magnet:?xt=urn:btih:example123...
```

The bot will automatically:
- React with ⏳ while processing
- React with ✅ if cached and ready
- React with ⏬ if currently downloading  
- React with ❌ if not cached (but requested)

### Commands

- `!status` - Check if bot is online
- `!help` - Show help information

### Status Messages

- 🎉 **"Magnet is cached! Starting downloads..."** - Files will download immediately
- 📥 **"Magnet is currently being downloaded by Alldebrid"** - Try again later
- ❌ **"Magnet is not cached"** - It's been requested, try again in a few minutes
- 🔽 **"Starting download: filename"** - Download has begun
- ✅ **"@user Download completed: filename"** - Download finished (you'll be pinged)

## UV Project Structure

```
discord-magnet-bot/
├── src/
│   └── dabu/
│       ├── __init__.py     # Package metadata
│       └── main.py         # Main bot code
├── pyproject.toml          # Project configuration and dependencies
├── README.md               # This file
├── .gitignore              # Git ignore rules
├── .python-version         # Python version specification
├── downloads/              # Downloaded files (created automatically)
├── bot.log                 # Log file (created automatically)
└── .venv/                  # Virtual environment (created by uv)
```

## UV Commands Reference

### Development Commands
```bash
# Install dependencies
uv sync

# Run the bot
uv run dabu

# Add a new dependency
uv add package-name

# Remove a dependency
uv remove package-name

# Update dependencies
uv lock --upgrade

# Check for outdated packages
uv tree

# Run with specific Python version
uv run --python 3.11 dabu
```

### Virtual Environment Commands
```bash
# Activate virtual environment
source .venv/bin/activate    # Unix/macOS
.venv\Scripts\activate       # Windows

# Deactivate
deactivate
```

## Benefits of Using UV

- 🚀 **Fast**: UV is 10-100x faster than pip
- 🔒 **Reliable**: Lock file ensures reproducible installs
- 🎯 **Modern**: Uses pyproject.toml standard
- 🔄 **Simple**: Single tool for virtual envs, dependencies, and running
- 📦 **Compatible**: Works with existing pip/PyPI ecosystem

## Logging

The bot logs to both:
- **Console**: Real-time status updates
- **bot.log**: Persistent log file with timestamps

Log entries include:
- Magnet processing attempts
- Download start/completion
- API responses and errors
- User interactions

## Configuration

### Environment Variables (Alternative)

Instead of editing the source code, you can set environment variables:

```bash
export DISCORD_BOT_TOKEN="your_token_here"
export ALLDEBRID_API_KEY="your_api_key_here"
uv run dabu
```

### Development vs Production

For development:
```bash
uv sync --dev    # Install dev dependencies if any
uv run dabu
```

For production:
```bash
uv sync --no-dev    # Install only production dependencies
uv run dabu
```

## Troubleshooting

### Common Issues

**"uv: command not found":**
- Install UV following the instructions above
- Make sure UV is in your PATH

**Bot not responding to magnet links:**
- Check that "Message Content Intent" is enabled in Discord Developer Portal
- Verify the bot has permission to read messages in the channel

**"Failed to upload magnet link to Alldebrid":**
- Verify your Alldebrid API key is correct
- Check your Alldebrid account status and limits

**Dependencies not installing:**
- Try `uv sync --reinstall` to force reinstall
- Check Python version compatibility with `uv python list`

### Debug Mode

To enable more detailed logging, edit `src/dabu/main.py`:

```python
logging.basicConfig(
    level=logging.DEBUG,  # Change from INFO to DEBUG
    # ... rest of config
)
```

## Security Notes

- Never commit your Discord bot token or Alldebrid API key to version control
- The bot only downloads to the local `downloads/` folder
- All downloads are logged for audit purposes
- Consider using environment variables for sensitive configuration

## Cross-Platform Compatibility

This bot runs on:
- ✅ Windows
- ✅ macOS  
- ✅ Linux

UV handles platform-specific virtual environments automatically.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run `uv sync` to ensure dependencies are correct
5. Test your changes
6. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

---

**Note**: This bot is for personal use. Ensure you comply with Discord's Terms of Service and your local laws regarding torrenting.