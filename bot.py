import discord
from discord.ext import commands
from discord.ui import Button, View
import aiohttp
import os
import asyncio
import datetime

# Bot setup
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents, help_command=None)

# === ANIME TRAILER COG ===
class TrailerView(View):
    def __init__(self, anime_title, videos, current_index=0):
        super().__init__(timeout=60)
        self.anime_title = anime_title
        self.videos = videos
        self.current_index = current_index
        
    @discord.ui.button(label="⬅️ Previous", style=discord.ButtonStyle.blurple, disabled=True)
    async def previous_button(self, interaction: discord.Interaction, button: Button):
        self.current_index -= 1
        await self.update_embed(interaction)
        
    @discord.ui.button(label="Next ➡️", style=discord.ButtonStyle.green)
    async def next_button(self, interaction: discord.Interaction, button: Button):
        self.current_index += 1
        await self.update_embed(interaction)
    
    @discord.ui.button(label="🔍 Load More", style=discord.ButtonStyle.gray)
    async def more_results_button(self, interaction: discord.Interaction, button: Button):
        await interaction.response.defer()
        
        try:
            async with aiohttp.ClientSession() as session:
                search_url = "https://www.googleapis.com/youtube/v3/search"
                params = {
                    'part': 'snippet',
                    'q': f'{self.anime_title} official trailer',
                    'type': 'video',
                    'videoDuration': 'medium',
                    'maxResults': 10,
                    'key': os.getenv('YOUTUBE_API_KEY')
                }
                
                async with session.get(search_url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        if data['items']:
                            self.videos = data['items']
                            self.current_index = 0
                            await self.update_embed(interaction)
                        else:
                            await interaction.followup.send("❌ Tidak ada hasil tambahan", ephemeral=True)
        except Exception as e:
            await interaction.followup.send(f"❌ Error: {str(e)}", ephemeral=True)
    
    async def update_embed(self, interaction: discord.Interaction):
        if 0 <= self.current_index < len(self.videos):
            video = self.videos[self.current_index]
            video_id = video['id']['videoId']
            video_title = video['snippet']['title']
            channel_title = video['snippet']['channelTitle']
            
            embed = discord.Embed(
                title=video_title,
                description=f"Channel: {channel_title}",
                color=0xff0000,
                url=f"https://www.youtube.com/watch?v={video_id}"
            )
            embed.set_author(name=f"Trailer untuk: {self.anime_title}")
            embed.set_thumbnail(url=video['snippet']['thumbnails']['high']['url'])
            embed.add_field(name="📊 Hasil", value=f"{self.current_index + 1}/{len(self.videos)}", inline=True)
            embed.add_field(name="🎬 Tipe", value="Official Trailer", inline=True)
            embed.add_field(name="🔗 Sumber", value="YouTube", inline=True)
            embed.set_footer(text="Klik judul untuk menonton di YouTube • Timeout: 60 detik")
            
            # Update button states
            self.previous_button.disabled = (self.current_index == 0)
            self.next_button.disabled = (self.current_index == len(self.videos) - 1)
            
            await interaction.response.edit_message(embed=embed, view=self)
        else:
            await interaction.response.send_message("❌ Index tidak valid", ephemeral=True)

# === HELP COG ===
class HelpView(View):
    def __init__(self, ctx):
        super().__init__(timeout=60)
        self.ctx = ctx
    
    @discord.ui.button(label="Anime", style=discord.ButtonStyle.red, emoji="🎌")
    async def anime_button(self, interaction: discord.Interaction, button: Button):
        if interaction.user != self.ctx.author:
            await interaction.response.send_message("❌ Ini bukan help command untuk kamu!", ephemeral=True)
            return
            
        embed = discord.Embed(
            title="🎌 ANIME COMMANDS",
            description="Command untuk pencarian anime",
            color=0xff0000
        )
        
        anime_commands = [
            "**!trailer** - Cari trailer anime di YouTube dengan navigasi",
            "**!animeinfo** - Cari informasi anime"
        ]
        
        embed.add_field(name="Commands", value="\n".join(anime_commands), inline=False)
        embed.set_footer(text="Klik kategori lain untuk melihat command lainnya")
        
        await interaction.response.edit_message(embed=embed)
    
    @discord.ui.button(label="Moderation", style=discord.ButtonStyle.blurple, emoji="🛡️")
    async def mod_button(self, interaction: discord.Interaction, button: Button):
        if interaction.user != self.ctx.author:
            await interaction.response.send_message("❌ Ini bukan help command untuk kamu!", ephemeral=True)
            return
            
        embed = discord.Embed(
            title="🛡️ MODERATION COMMANDS",
            description="Command untuk moderasi server",
            color=0x0000ff
        )
        
        mod_commands = [
            "**!clear** - Hapus pesan (default: 5 pesan)",
            "**!kick** - Kick member dari server", 
            "**!ban** - Ban member dari server",
            "**!unban** - Unban member dari server"
        ]
        
        embed.add_field(name="Commands", value="\n".join(mod_commands), inline=False)
        embed.set_footer(text="Klik kategori lain untuk melihat command lainnya")
        
        await interaction.response.edit_message(embed=embed)
    
    @discord.ui.button(label="Utility", style=discord.ButtonStyle.green, emoji="🔧")
    async def utility_button(self, interaction: discord.Interaction, button: Button):
        if interaction.user != self.ctx.author:
            await interaction.response.send_message("❌ Ini bukan help command untuk kamu!", ephemeral=True)
            return
            
        embed = discord.Embed(
            title="🔧 UTILITY COMMANDS",
            description="Command utility yang berguna",
            color=0x00ff00
        )
        
        utility_commands = [
            "**!ping** - Cek latency bot",
            "**!serverinfo** - Info server",
            "**!userinfo** - Info user", 
            "**!avatar** - Dapatkan avatar user"
        ]
        
        embed.add_field(name="Commands", value="\n".join(utility_commands), inline=False)
        embed.set_footer(text="Klik kategori lain untuk melihat command lainnya")
        
        await interaction.response.edit_message(embed=embed)

# === BOT COMMANDS ===
@bot.event
async def on_ready():
    print(f'🤖 {bot.user} telah online!')
    print(f'📊 Terhubung ke {len(bot.guilds)} server')
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name="!help"))

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        await ctx.send("❌ Command tidak ditemukan. Ketik `!help` untuk melihat command yang tersedia.")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("❌ Argument tidak lengkap. Cek `!help` untuk penggunaan command.")
    else:
        await ctx.send(f"❌ Terjadi error: {str(error)}")

# === ANIME COMMANDS ===
@bot.command(name='trailer')
async def trailer(ctx, *, anime_title):
    """Cari trailer anime di YouTube dengan navigasi"""
    
    youtube_api_key = os.getenv('YOUTUBE_API_KEY')
    if not youtube_api_key:
        await ctx.send("❌ YouTube API key belum diatur. Silakan hubungi admin bot.")
        return

    # Show searching message
    search_msg = await ctx.send(f"🔍 Mencari trailer **{anime_title}**...")

    try:
        async with aiohttp.ClientSession() as session:
            # Search YouTube
            search_url = "https://www.googleapis.com/youtube/v3/search"
            params = {
                'part': 'snippet',
                'q': f'{anime_title} official trailer',
                'type': 'video',
                'videoDuration': 'medium',
                'maxResults': 5,
                'key': youtube_api_key
            }

            async with session.get(search_url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    if data['items']:
                        videos = data['items']
                        
                        # Create view with buttons
                        view = TrailerView(anime_title, videos)
                        
                        # Get first video
                        first_video = videos[0]
                        video_id = first_video['id']['videoId']
                        video_title = first_video['snippet']['title']
                        channel_title = first_video['snippet']['channelTitle']
                        
                        # Create embed
                        embed = discord.Embed(
                            title=video_title,
                            description=f"Channel: {channel_title}",
                            color=0xff0000,
                            url=f"https://www.youtube.com/watch?v={video_id}"
                        )
                        embed.set_author(name=f"Trailer untuk: {anime_title}")
                        embed.set_thumbnail(url=first_video['snippet']['thumbnails']['high']['url'])
                        embed.add_field(name="📊 Hasil", value=f"1/{len(videos)}", inline=True)
                        embed.add_field(name="🎬 Tipe", value="Official Trailer", inline=True)
                        embed.add_field(name="🔗 Sumber", value="YouTube", inline=True)
                        embed.set_footer(text="Klik judul untuk menonton di YouTube • Timeout: 60 detik")
                        
                        await search_msg.delete()
                        await ctx.send(embed=embed, view=view)
                    else:
                        await search_msg.edit(content=f"❌ Tidak ditemukan trailer untuk **{anime_title}**")
                else:
                    await search_msg.edit(content="❌ Gagal menghubungi YouTube API")
    
    except Exception as e:
        await search_msg.edit(content=f"❌ Error: {str(e)}")

@bot.command(name='animeinfo')
async def anime_info(ctx, *, anime_title):
    """Cari informasi anime"""
    await ctx.send(f"🎌 Fitur info anime untuk **{anime_title}** sedang dalam pengembangan!")

# === MODERATION COMMANDS ===
@bot.command(name='clear')
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int = 5):
    """Hapus pesan (default: 5 pesan)"""
    if amount > 100:
        await ctx.send("❌ Tidak bisa menghapus lebih dari 100 pesan sekaligus")
        return
    
    deleted = await ctx.channel.purge(limit=amount + 1)
    msg = await ctx.send(f"🗑️ Menghapus {len(deleted) - 1} pesan...")
    await asyncio.sleep(2)
    await msg.delete()

@bot.command(name='kick')
@commands.has_permissions(kick_members=True)
async def kick(ctx, member: discord.Member, *, reason=None):
    """Kick member dari server"""
    await member.kick(reason=reason)
    await ctx.send(f'👢 {member.mention} telah di-kick. Alasan: {reason}')

@bot.command(name='ban')
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member, *, reason=None):
    """Ban member dari server"""
    await member.ban(reason=reason)
    await ctx.send(f'🔨 {member.mention} telah di-ban. Alasan: {reason}')

@bot.command(name='unban')
@commands.has_permissions(ban_members=True)
async def unban(ctx, *, member):
    """Unban member dari server"""
    banned_users = await ctx.guild.bans()
    
    for ban_entry in banned_users:
        user = ban_entry.user
        if user.name == member or user.id == int(member):
            await ctx.guild.unban(user)
            await ctx.send(f'✅ {user.mention} telah di-unban!')
            return
    
    await ctx.send(f"❌ {member} tidak ditemukan dalam daftar ban")

# === UTILITY COMMANDS ===
@bot.command(name='ping')
async def ping(ctx):
    """Cek latency bot"""
    latency = round(bot.latency * 1000)
    embed = discord.Embed(
        title="🏓 Pong!",
        description=f"Latency: **{latency}ms**",
        color=0x00ff00
    )
    await ctx.send(embed=embed)

@bot.command(name='serverinfo')
async def server_info(ctx):
    """Info server"""
    guild = ctx.guild
    embed = discord.Embed(
        title=f"🖥️ Info Server: {guild.name}",
        color=0x00ff00
    )
    embed.add_field(name="👥 Members", value=guild.member_count, inline=True)
    embed.add_field(name="📅 Created", value=guild.created_at.strftime("%Y-%m-%d"), inline=True)
    embed.add_field(name="👑 Owner", value=guild.owner.mention, inline=True)
    embed.add_field(name="🔢 Boost Level", value=guild.premium_tier, inline=True)
    embed.add_field(name="🚀 Boosts", value=guild.premium_subscription_count, inline=True)
    embed.add_field(name="📁 Channels", value=len(guild.channels), inline=True)
    embed.set_thumbnail(url=guild.icon.url if guild.icon else None)
    await ctx.send(embed=embed)

@bot.command(name='userinfo')
async def user_info(ctx, member: discord.Member = None):
    """Info user"""
    if member is None:
        member = ctx.author
    
    embed = discord.Embed(
        title=f"👤 Info User: {member}",
        color=member.color
    )
    embed.add_field(name="🆔 ID", value=member.id, inline=True)
    embed.add_field(name="📅 Joined", value=member.joined_at.strftime("%Y-%m-%d"), inline=True)
    embed.add_field(name="🎭 Top Role", value=member.top_role.mention, inline=True)
    embed.add_field(name="🎂 Account Created", value=member.created_at.strftime("%Y-%m-%d"), inline=True)
    embed.add_field(name="🏷️ Nickname", value=member.nick or "None", inline=True)
    embed.add_field(name="🤖 Bot", value="Yes" if member.bot else "No", inline=True)
    embed.set_thumbnail(url=member.avatar.url if member.avatar else member.default_avatar.url)
    await ctx.send(embed=embed)

@bot.command(name='avatar')
async def avatar(ctx, member: discord.Member = None):
    """Dapatkan avatar user"""
    if member is None:
        member = ctx.author
    
    embed = discord.Embed(title=f"🖼️ Avatar {member}", color=0x00ff00)
    embed.set_image(url=member.avatar.url if member.avatar else member.default_avatar.url)
    await ctx.send(embed=embed)

# === HELP COMMAND ===
@bot.command(name='help')
async def custom_help(ctx, command_name=None):
    """Menampilkan semua command atau info command spesifik"""
    
    if command_name:
        # Show specific command help
        command = bot.get_command(command_name)
        if command:
            embed = discord.Embed(
                title=f"📖 Help: !{command.name}",
                description=command.help or "Tidak ada deskripsi",
                color=0x7289DA
            )
            embed.add_field(name="Usage", value=f"```!{command.name} {command.signature}```", inline=False)
            
            if command.aliases:
                embed.add_field(name="Aliases", value=", ".join(command.aliases), inline=True)
            
            await ctx.send(embed=embed)
        else:
            await ctx.send(f"❌ Command `{command_name}` tidak ditemukan!")
    else:
        # Show main help with buttons
        embed = discord.Embed(
            title="🤖 BOT COMMAND HELP",
            description="Pilih kategori di bawah untuk melihat commands:\n\n**Total Commands:** {}\n**Prefix:** !".format(len([c for c in bot.commands])),
            color=0x7289DA
        )
        
        embed.add_field(
            name="🎌 Anime Commands",
            value="Pencarian trailer dan info anime",
            inline=True
        )
        
        embed.add_field(
            name="🛡️ Moderation Commands", 
            value="Moderasi dan management server",
            inline=True
        )
        
        embed.add_field(
            name="🔧 Utility Commands",
            value="Utility dan info server",
            inline=True
        )
        
        embed.set_footer(text="Klik button untuk melihat commands • Timeout: 60 detik")
        
        view = HelpView(ctx)
        await ctx.send(embed=embed, view=view)

# === RUN BOT ===
if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    token = os.getenv('DISCORD_TOKEN')
    if not token:
        print("❌ DISCORD_TOKEN tidak ditemukan di file .env")
    else:
        print("🚀 Starting Bot...")
        bot.run(token)