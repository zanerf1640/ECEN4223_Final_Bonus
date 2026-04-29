"""
discord bot that sends move/stop commands to the bridge server.
Uses discord.py (v2) with application commands (slash commands).

Environment variables:
 - DISCORD_TOKEN
 - BRIDGE_URL (default http://localhost:5000)
 - ALLOWED_CHANNEL_ID (optional, if set the bot only accepts commands in that channel)

Commands:
 - /move duration:float speed:float
 - /stop
"""
import os
import asyncio
import aiohttp
import logging

import discord
from discord import app_commands

logging.basicConfig(level=logging.INFO)

TOKEN = os.environ.get('DISCORD_TOKEN')
BRIDGE_URL = os.environ.get('BRIDGE_URL', 'http://localhost:5000')
ALLOWED_CHANNEL_ID = os.environ.get('ALLOWED_CHANNEL_ID')

class MoveBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        # register commands; prefer guild-specific registration when GUILD_ID is provided for instant availability
        @self.tree.command(name='move', description='Move the robot (linear and optional angular)')
        @app_commands.describe(duration='Duration in seconds', speed='Linear speed in m/s', angular='Angular speed in rad/s (yaw)')
        async def move(interaction: discord.Interaction, duration: float = 2.0, speed: float = 1.0, angular: float = 0.0):
            # channel restriction
            if ALLOWED_CHANNEL_ID and str(interaction.channel_id) != str(ALLOWED_CHANNEL_ID):
                await interaction.response.send_message('This bot is restricted to a different channel.', ephemeral=True)
                return
            await interaction.response.defer()
            async with aiohttp.ClientSession() as sess:
                try:
                    payload = {'duration': duration, 'speed': speed, 'angular': angular}
                    async with sess.post(f'{BRIDGE_URL}/move', json=payload, timeout=30) as resp:
                        if resp.status != 200:
                            text = await resp.text()
                            await interaction.followup.send(f'Error from bridge: {resp.status} - {text}')
                            return
                        data = await resp.json()
                        await interaction.followup.send(f'Run complete: {data}')
                except Exception as e:
                    await interaction.followup.send(f'Failed to call bridge: {e}')

        @self.tree.command(name='stop', description='Emergency stop')
        async def stop(interaction: discord.Interaction):
            if ALLOWED_CHANNEL_ID and str(interaction.channel_id) != str(ALLOWED_CHANNEL_ID):
                await interaction.response.send_message('This bot is restricted to a different channel.', ephemeral=True)
                return
            await interaction.response.defer()
            async with aiohttp.ClientSession() as sess:
                try:
                    async with sess.post(f'{BRIDGE_URL}/stop', timeout=10) as resp:
                        text = await resp.text()
                        await interaction.followup.send(f'Stop sent: {text}')
                except Exception as e:
                    await interaction.followup.send(f'Failed to call bridge: {e}')

        # Prefer guild-specific sync for immediate availability
        GUILD_ID = os.environ.get('GUILD_ID')
        if GUILD_ID:
            try:
                guild_obj = discord.Object(id=int(GUILD_ID))
                await self.tree.sync(guild=guild_obj)
                print(f'Registered commands to guild {GUILD_ID}')
            except Exception as e:
                print('Failed guild sync, falling back to global sync:', e)
                await self.tree.sync()
        else:
            await self.tree.sync()


if __name__ == '__main__':
    if not TOKEN:
        print('DISCORD_TOKEN not set. Create a Discord application and set DISCORD_TOKEN in the environment.')
        raise SystemExit(1)

    bot = MoveBot()
    bot.run(TOKEN)
