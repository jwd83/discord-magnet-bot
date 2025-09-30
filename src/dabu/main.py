import discord
from discord.ext import commands, tasks
import requests
import re
import os
import logging
import asyncio
from datetime import datetime
from urllib.parse import urlparse, unquote
import aiofiles
import aiohttp

# Configuration - Replace with your actual tokens
DISCORD_BOT_TOKEN = 'YOUR_DISCORD_BOT_TOKEN_HERE'
ALLDEBRID_API_KEY = 'YOUR_ALLDEBRID_API_KEY_HERE'

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Create downloads directory
DOWNLOADS_DIR = 'downloads'
if not os.path.exists(DOWNLOADS_DIR):
    os.makedirs(DOWNLOADS_DIR)
    logger.info(f"Created downloads directory: {DOWNLOADS_DIR}")

class AlldebridAPI:
    """Handler for Alldebrid API operations"""
    
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = 'https://api.alldebrid.com/v4'
        self.session = None
    
    async def get_session(self):
        if self.session is None:
            self.session = aiohttp.ClientSession()
        return self.session
    
    async def close_session(self):
        if self.session:
            await self.session.close()
            self.session = None
    
    async def upload_magnet(self, magnet_link):
        """Upload magnet link to Alldebrid"""
        session = await self.get_session()
        url = f"{self.base_url}/magnet/upload"
        data = {
            'agent': 'DiscordBot',
            'apikey': self.api_key,
            'magnets[]': magnet_link
        }
        
        try:
            async with session.post(url, data=data) as response:
                if response.status == 200:
                    result = await response.json()
                    logger.info(f"Magnet upload response: {result}")
                    return result
                else:
                    logger.error(f"Failed to upload magnet: {response.status}")
                    return None
        except Exception as e:
            logger.error(f"Error uploading magnet: {e}")
            return None
    
    async def get_magnet_status(self, magnet_id):
        """Check status of uploaded magnet"""
        session = await self.get_session()
        url = f"{self.base_url}/magnet/status"
        params = {
            'agent': 'DiscordBot',
            'apikey': self.api_key,
            'id': magnet_id
        }
        
        try:
            async with session.get(url, params=params) as response:
                if response.status == 200:
                    result = await response.json()
                    logger.info(f"Magnet status response: {result}")
                    return result
                else:
                    logger.error(f"Failed to get magnet status: {response.status}")
                    return None
        except Exception as e:
            logger.error(f"Error getting magnet status: {e}")
            return None
    
    async def unlock_link(self, link):
        """Unlock a premium link"""
        session = await self.get_session()
        url = f"{self.base_url}/link/unlock"
        data = {
            'agent': 'DiscordBot',
            'apikey': self.api_key,
            'link': link
        }
        
        try:
            async with session.post(url, data=data) as response:
                if response.status == 200:
                    result = await response.json()
                    logger.info(f"Link unlock response: {result}")
                    return result
                else:
                    logger.error(f"Failed to unlock link: {response.status}")
                    return None
        except Exception as e:
            logger.error(f"Error unlocking link: {e}")
            return None

class DownloadManager:
    """Handles file downloads with chunked streaming"""
    
    def __init__(self, downloads_dir):
        self.downloads_dir = downloads_dir
        self.active_downloads = {}
    
    async def download_file(self, url, filename, user_id, channel):
        """Download file with chunked streaming"""
        try:
            # Sanitize filename
            filename = self.sanitize_filename(filename)
            filepath = os.path.join(self.downloads_dir, filename)
            
            logger.info(f"Starting download: {filename} for user {user_id}")
            await channel.send(f"🔽 Starting download: **{filename}**")
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        file_size = int(response.headers.get('content-length', 0))
                        downloaded = 0
                        
                        async with aiofiles.open(filepath, 'wb') as file:
                            async for chunk in response.content.iter_chunked(8192):
                                await file.write(chunk)
                                downloaded += len(chunk)
                        
                        logger.info(f"Download completed: {filename}")
                        await channel.send(f"✅ <@{user_id}> Download completed: **{filename}**")
                        return True
                    else:
                        logger.error(f"Failed to download {filename}: {response.status}")
                        await channel.send(f"❌ Failed to download **{filename}**: HTTP {response.status}")
                        return False
                        
        except Exception as e:
            logger.error(f"Error downloading {filename}: {e}")
            await channel.send(f"❌ Error downloading **{filename}**: {str(e)}")
            return False
    
    def sanitize_filename(self, filename):
        """Sanitize filename for safe filesystem usage"""
        # Remove or replace invalid characters
        invalid_chars = r'<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        
        # Limit length
        if len(filename) > 200:
            name, ext = os.path.splitext(filename)
            filename = name[:190] + ext
        
        return filename

class MagnetBot(commands.Bot):
    """Discord bot for handling magnet links"""
    
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix='!', intents=intents)
        
        self.alldebrid = AlldebridAPI(ALLDEBRID_API_KEY)
        self.download_manager = DownloadManager(DOWNLOADS_DIR)
        
        # Regex pattern for magnet links
        self.magnet_pattern = re.compile(r'magnet:\?[^\s]+')
    
    async def on_ready(self):
        logger.info(f'{self.user} has connected to Discord!')
        print(f'{self.user} is online and ready!')
    
    async def on_message(self, message):
        # Ignore messages from the bot itself
        if message.author == self.user:
            return
        
        # Check for magnet links in the message
        magnet_links = self.magnet_pattern.findall(message.content)
        
        if magnet_links:
            for magnet_link in magnet_links:
                await self.process_magnet_link(magnet_link, message)
        
        # Process other commands
        await self.process_commands(message)
    
    async def process_magnet_link(self, magnet_link, message):
        """Process a magnet link through Alldebrid"""
        try:
            user_id = message.author.id
            channel = message.channel
            
            logger.info(f"Processing magnet link from user {user_id}")
            
            # React to show we're processing
            await message.add_reaction('⏳')
            
            # Upload magnet to Alldebrid
            upload_result = await self.alldebrid.upload_magnet(magnet_link)
            
            if not upload_result or not upload_result.get('success'):
                await channel.send("❌ Failed to upload magnet link to Alldebrid")
                await message.remove_reaction('⏳', self.user)
                return
            
            magnet_id = upload_result['data']['magnets'][0]['id']
            
            # Check magnet status
            status_result = await self.alldebrid.get_magnet_status(magnet_id)
            
            if not status_result or not status_result.get('success'):
                await channel.send("❌ Failed to check magnet status")
                await message.remove_reaction('⏳', self.user)
                return
            
            magnet_data = status_result['data']['magnets']
            
            if magnet_data['status'] == 'Ready':
                # Magnet is cached and ready
                await message.add_reaction('✅')
                await message.remove_reaction('⏳', self.user)
                
                # Get links and start downloads
                links = magnet_data['links']
                if links:
                    await channel.send(f"🎉 Magnet is cached! Starting downloads...")
                    
                    for link_data in links:
                        link_url = link_data['link']
                        filename = link_data['filename']
                        
                        # Unlock the link
                        unlock_result = await self.alldebrid.unlock_link(link_url)
                        
                        if unlock_result and unlock_result.get('success'):
                            download_url = unlock_result['data']['link']
                            
                            # Start download in background
                            asyncio.create_task(
                                self.download_manager.download_file(
                                    download_url, filename, user_id, channel
                                )
                            )
                        else:
                            await channel.send(f"❌ Failed to unlock link for: **{filename}**")
                else:
                    await channel.send("❌ No files found in the magnet")
                    
            elif magnet_data['status'] == 'Downloading':
                await message.add_reaction('⏬')
                await message.remove_reaction('⏳', self.user)
                await channel.send("📥 Magnet is currently being downloaded by Alldebrid. Please try again later.")
                
            else:
                await message.add_reaction('❌')
                await message.remove_reaction('⏳', self.user)
                await channel.send("❌ Magnet is not cached. It has been requested - please try again in a few minutes.")
                
        except Exception as e:
            logger.error(f"Error processing magnet link: {e}")
            await channel.send(f"❌ Error processing magnet link: {str(e)}")
            await message.clear_reactions()
    
    async def close(self):
        await self.alldebrid.close_session()
        await super().close()

def create_bot():
    """Factory function to create the bot instance"""
    return MagnetBot()

def main():
    """Main entry point for the bot"""
    if DISCORD_BOT_TOKEN == 'YOUR_DISCORD_BOT_TOKEN_HERE':
        print("❌ Please set your Discord bot token in the DISCORD_BOT_TOKEN variable")
        exit(1)
    
    if ALLDEBRID_API_KEY == 'YOUR_ALLDEBRID_API_KEY_HERE':
        print("❌ Please set your Alldebrid API key in the ALLDEBRID_API_KEY variable")
        exit(1)
    
    bot = create_bot()
    
    # Add bot commands
    @bot.command(name='status')
    async def status(ctx):
        """Check bot status"""
        await ctx.send("✅ Bot is online and ready to process magnet links!")

    @bot.command(name='help')
    async def help_command(ctx):
        """Show help information"""
        help_text = """
**Magnet Bot Help**

This bot automatically processes magnet links posted in chat:

🔗 **Just paste a magnet link** - The bot will automatically detect and process it
⏳ **Processing** - Bot adds a ⏳ reaction while processing
✅ **Cached** - If the torrent is already cached, downloads start immediately  
⏬ **Downloading** - If Alldebrid is currently downloading, wait and try again
❌ **Not Cached** - Torrent has been requested, try again in a few minutes

**Commands:**
`!status` - Check if bot is online
`!help` - Show this help message

Files are downloaded to the `downloads/` folder and you'll be pinged when complete!
        """
        await ctx.send(help_text)
    
    try:
        bot.run(DISCORD_BOT_TOKEN)
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Bot error: {e}")

if __name__ == "__main__":
    main()