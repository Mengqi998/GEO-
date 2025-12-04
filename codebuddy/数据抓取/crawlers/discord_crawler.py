import asyncio
import discord
from typing import List, Dict
from datetime import datetime, timedelta
from loguru import logger
from .base_crawler import BaseCrawler

class DiscordCrawler(BaseCrawler):
    """Discord社区爬虫"""
    
    def __init__(self, config: Dict):
        super().__init__(config)
        self.token = config.get('DISCORD_TOKEN', '')
        self.guild_ids = config.get('guild_ids', [])
        self.channels = config.get('channels', [])
        
    def crawl(self) -> List[Dict]:
        """抓取Discord消息中的负面反馈"""
        if not self.token:
            logger.warning("未配置Discord Token，跳过Discord抓取")
            return []
        
        try:
            return asyncio.run(self._async_crawl())
        except Exception as e:
            logger.error(f"Discord抓取失败: {e}")
            return []
    
    async def _async_crawl(self) -> List[Dict]:
        """异步抓取Discord消息"""
        intents = discord.Intents.default()
        intents.message_content = True
        
        client = discord.Client(intents=intents)
        messages = []
        
        @client.event
        async def on_ready():
            logger.info(f'Discord客户端已连接: {client.user}')
            
            try:
                for guild_id in self.guild_ids:
                    guild = client.get_guild(guild_id)
                    if not guild:
                        continue
                    
                    for channel in guild.text_channels:
                        if self.channels and channel.name not in self.channels:
                            continue
                        
                        # 获取最近24小时的消息
                        after = datetime.now() - timedelta(hours=24)
                        
                        async for message in channel.history(limit=100, after=after):
                            if self.is_negative_content(message.content):
                                processed_message = self._process_message(message)
                                if processed_message:
                                    messages.append(processed_message)
                
            except Exception as e:
                logger.error(f"Discord消息抓取错误: {e}")
            finally:
                await client.close()
        
        await client.start(self.token)
        return messages
    
    def _process_message(self, message) -> Dict:
        """处理Discord消息"""
        return {
            'platform': 'discord',
            'source_url': f'https://discord.com/channels/{message.guild.id}/{message.channel.id}/{message.id}',
            'title': f'Discord消息 - {message.channel.name}',
            'content': message.content,
            'author': str(message.author),
            'created_at': message.created_at.isoformat(),
            'raw_data': {
                'guild_id': message.guild.id,
                'channel_id': message.channel.id,
                'message_id': message.id,
                'reactions': len(message.reactions),
                'attachments': len(message.attachments)
            }
        }