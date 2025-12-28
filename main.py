import disnake
from disnake.ext import commands, tasks
from datetime import datetime, timedelta
import json
import os
import shutil
from collections import defaultdict

TOKEN = "ТMTQ1MjMwMjQzMzY2NDM2ODc3Mw.G7LQlM.KWmPgBFzDysdF2_KJMvl31A_gc5WtMjNpsOrno"

intents = disnake.Intents.default()
intents.message_content = True
intents.members = True
intents.voice_states = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)

STATS_FILE = "stats.json"

class StatsManager:
    
    @staticmethod
    def init_storage():
        try:
            if not os.path.exists(STATS_FILE):
                with open(STATS_FILE, 'w', encoding='utf-8') as f:
                    json.dump({}, f, ensure_ascii=False, indent=2)
                print(f"Создан файл статистики: {STATS_FILE}")
                return True
            return True
        except Exception as e:
            print(f"Ошибка создания файла: {e}")
            return False
    
    @staticmethod
    def load_stats():
        try:
            if not os.path.exists(STATS_FILE):
                StatsManager.init_storage()
                return {}
            
            with open(STATS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                print(f"Загружена статистика из {STATS_FILE}")
                return data
        except Exception as e:
            print(f"Ошибка загрузки статистики: {e}")
        return {}
    
    @staticmethod
    def save_stats(data):
        try:
            temp_file = STATS_FILE + ".tmp"
            
            with open(temp_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2, default=str)
            
            if os.path.exists(STATS_FILE):
                shutil.copy2(STATS_FILE, STATS_FILE + ".backup")
            
            os.replace(temp_file, STATS_FILE)
            
            print(f"Статистика сохранена в {STATS_FILE}")
            return True
            
        except Exception as e:
            print(f"Ошибка сохранения статистики: {e}")
            if os.path.exists(temp_file):
                try:
                    os.replace(temp_file, STATS_FILE)
                except:
                    pass
            return False

class UserStats:
    
    def __init__(self):
        self.data = defaultdict(lambda: {
            'messages': 0,
            'voice_time': defaultdict(lambda: 0.0),
            'voice_sessions': [],
            'join_date': None,
            'last_active': None,
            'username': None,
            'display_name': None,
            'joined_at': None,
            'server_stats': defaultdict(lambda: {
                'messages': 0,
                'voice_time': defaultdict(lambda: 0.0),
                'first_seen': None,
                'last_seen': None
            })
        })
        self.load_from_json()
    
    def load_from_json(self):
        json_data = StatsManager.load_stats()
        for user_id_str, user_data in json_data.items():
            user_id = int(user_id_str)
            self.data[user_id]['messages'] = user_data.get('messages', 0)
            
            voice_time_data = user_data.get('voice_time', {})
            for channel_id_str, seconds in voice_time_data.items():
                self.data[user_id]['voice_time'][int(channel_id_str)] = seconds
            
            self.data[user_id]['join_date'] = user_data.get('join_date')
            if self.data[user_id]['join_date']:
                self.data[user_id]['join_date'] = datetime.fromisoformat(self.data[user_id]['join_date'])
            
            self.data[user_id]['last_active'] = user_data.get('last_active')
            if self.data[user_id]['last_active']:
                self.data[user_id]['last_active'] = datetime.fromisoformat(self.data[user_id]['last_active'])
            
            self.data[user_id]['username'] = user_data.get('username')
            self.data[user_id]['display_name'] = user_data.get('display_name')
            self.data[user_id]['joined_at'] = user_data.get('joined_at')
            if self.data[user_id]['joined_at']:
                self.data[user_id]['joined_at'] = datetime.fromisoformat(self.data[user_id]['joined_at'])
            
            server_stats_data = user_data.get('server_stats', {})
            for server_id_str, server_data in server_stats_data.items():
                server_id = int(server_id_str)
                self.data[user_id]['server_stats'][server_id]['messages'] = server_data.get('messages', 0)
                
                server_voice_time = server_data.get('voice_time', {})
                for channel_id_str, seconds in server_voice_time.items():
                    self.data[user_id]['server_stats'][server_id]['voice_time'][int(channel_id_str)] = seconds
                
                self.data[user_id]['server_stats'][server_id]['first_seen'] = server_data.get('first_seen')
                if self.data[user_id]['server_stats'][server_id]['first_seen']:
                    self.data[user_id]['server_stats'][server_id]['first_seen'] = datetime.fromisoformat(
                        self.data[user_id]['server_stats'][server_id]['first_seen']
                    )
                
                self.data[user_id]['server_stats'][server_id]['last_seen'] = server_data.get('last_seen')
                if self.data[user_id]['server_stats'][server_id]['last_seen']:
                    self.data[user_id]['server_stats'][server_id]['last_seen'] = datetime.fromisoformat(
                        self.data[user_id]['server_stats'][server_id]['last_seen']
                    )
    
    def save_to_json(self):
        save_data = {}
        for user_id, user_data in self.data.items():
            save_data[str(user_id)] = {
                'messages': user_data['messages'],
                'voice_time': {str(k): v for k, v in user_data['voice_time'].items()},
                'join_date': user_data['join_date'].isoformat() if user_data['join_date'] else None,
                'last_active': user_data['last_active'].isoformat() if user_data['last_active'] else None,
                'username': user_data['username'],
                'display_name': user_data['display_name'],
                'joined_at': user_data['joined_at'].isoformat() if user_data['joined_at'] else None,
                'server_stats': {}
            }
            
            for server_id, server_data in user_data['server_stats'].items():
                save_data[str(user_id)]['server_stats'][str(server_id)] = {
                    'messages': server_data['messages'],
                    'voice_time': {str(k): v for k, v in server_data['voice_time'].items()},
                    'first_seen': server_data['first_seen'].isoformat() if server_data['first_seen'] else None,
                    'last_seen': server_data['last_seen'].isoformat() if server_data['last_seen'] else None
                }
        
        return StatsManager.save_stats(save_data)
    
    def add_message(self, user, guild_id):
        now = datetime.now()
        self.data[user.id]['messages'] += 1
        self.data[user.id]['last_active'] = now
        self.data[user.id]['username'] = str(user.name)
        self.data[user.id]['display_name'] = str(user.display_name)
        
        if isinstance(user, disnake.Member) and user.joined_at:
            self.data[user.id]['joined_at'] = user.joined_at
        
        if guild_id:
            server_stats = self.data[user.id]['server_stats'][guild_id]
            server_stats['messages'] += 1
            server_stats['last_seen'] = now
            
            if not server_stats['first_seen']:
                server_stats['first_seen'] = now
    
    def add_voice_time(self, user_id, channel_id, seconds, guild_id=None):
        now = datetime.now()
        self.data[user_id]['voice_time'][channel_id] += seconds
        self.data[user_id]['last_active'] = now
        
        if guild_id:
            server_stats = self.data[user_id]['server_stats'][guild_id]
            server_stats['voice_time'][channel_id] += seconds
            server_stats['last_seen'] = now
            
            if not server_stats['first_seen']:
                server_stats['first_seen'] = now
    
    def get_user_stats(self, user_id):
        return self.data.get(user_id)
    
    def get_server_stats(self, user_id, guild_id):
        if user_id in self.data:
            return self.data[user_id]['server_stats'].get(guild_id)
        return None
    
    def get_total_voice_time(self, user_id, guild_id=None):
        if user_id in self.data:
            if guild_id:
                server_stats = self.data[user_id]['server_stats'].get(guild_id)
                if server_stats:
                    return sum(server_stats['voice_time'].values())
                return 0.0
            else:
                return sum(self.data[user_id]['voice_time'].values())
        return 0.0
    
    def get_total_messages(self, user_id, guild_id=None):
        if user_id in self.data:
            if guild_id:
                server_stats = self.data[user_id]['server_stats'].get(guild_id)
                if server_stats:
                    return server_stats['messages']
                return 0
            else:
                return self.data[user_id]['messages']
        return 0
    
    def get_top_messages(self, limit=10, guild_id=None):
        users = []
        for uid, data in self.data.items():
            if guild_id:
                server_stats = data['server_stats'].get(guild_id)
                if server_stats and server_stats['messages'] > 0:
                    users.append((uid, server_stats['messages']))
            else:
                if data['messages'] > 0:
                    users.append((uid, data['messages']))
        return sorted(users, key=lambda x: x[1], reverse=True)[:limit]
    
    def get_top_voice(self, limit=10, guild_id=None):
        users = []
        for uid, data in self.data.items():
            if guild_id:
                server_stats = data['server_stats'].get(guild_id)
                if server_stats:
                    total_voice = sum(server_stats['voice_time'].values())
                    if total_voice > 0:
                        users.append((uid, total_voice))
            else:
                total_voice = sum(data['voice_time'].values())
                if total_voice > 0:
                    users.append((uid, total_voice))
        return sorted(users, key=lambda x: x[1], reverse=True)[:limit]

print("Проверка и создание файлов JSON...")
StatsManager.init_storage()
stats = UserStats()

@tasks.loop(minutes=5)
async def auto_save_stats():
    if stats.save_to_json():
        print(f"Автосохранение: {datetime.now().strftime('%H:%M:%S')}")

@bot.event
async def on_ready():
    print(f"Бот {bot.user} успешно запущен!")
    print(f"Серверов: {len(bot.guilds)}")
    print(f"Пользователей в статистике: {len(stats.data)}")
    print("=" * 50)
    
    auto_save_stats.start()
    
    await bot.change_presence(
        activity=disnake.Activity(
            type=disnake.ActivityType.watching,
            name="статистику сервера"
        ),
        status=disnake.Status.online
    )

@bot.event
async def on_message(message):
    if message.author.bot:
        return
    
    stats.add_message(message.author, message.guild.id if message.guild else None)
    
    await bot.process_commands(message)

voice_entries = {}

@bot.event
async def on_voice_state_update(member, before, after):
    user_id = member.id
    now = datetime.now()
    guild_id = member.guild.id if member.guild else None
    
    if before.channel is None and after.channel is not None:
        voice_entries[user_id] = {
            'start_time': now,
            'channel_id': after.channel.id,
            'user_name': member.display_name,
            'guild_id': guild_id
        }
    
    elif before.channel is not None and after.channel is None:
        if user_id in voice_entries:
            entry = voice_entries.pop(user_id)
            time_spent = (now - entry['start_time']).total_seconds()
            if time_spent > 0:
                stats.add_voice_time(user_id, entry['channel_id'], time_spent, entry['guild_id'])
    
    elif before.channel is not None and after.channel is not None and before.channel.id != after.channel.id:
        if user_id in voice_entries:
            entry = voice_entries.pop(user_id)
            time_spent = (now - entry['start_time']).total_seconds()
            if time_spent > 0:
                stats.add_voice_time(user_id, entry['channel_id'], time_spent, entry['guild_id'])
        
        voice_entries[user_id] = {
            'start_time': now,
            'channel_id': after.channel.id,
            'user_name': member.display_name,
            'guild_id': guild_id
        }

@bot.event
async def on_member_join(member):
    stats.data[member.id]['joined_at'] = member.joined_at
    stats.data[member.id]['username'] = str(member.name)
    stats.data[member.id]['display_name'] = str(member.display_name)

@bot.slash_command(name="статистика", description="Показать статистику пользователя")
async def user_stats(
    inter: disnake.ApplicationCommandInteraction,
    пользователь: disnake.Member = commands.Param(None, description="Пользователь")
):
    await inter.response.defer()
    
    target_user = пользователь or inter.author
    user_data = stats.get_user_stats(target_user.id)
    server_stats = stats.get_server_stats(target_user.id, inter.guild.id)
    
    if not user_data and not server_stats:
        embed = disnake.Embed(
            title="Статистика",
            description=f"У {target_user.mention} пока нет статистики.",
            color=disnake.Color.orange()
        )
        embed.set_thumbnail(url=target_user.display_avatar.url)
        await inter.edit_original_response(embed=embed)
        return
    
    join_date = None
    if isinstance(target_user, disnake.Member) and target_user.joined_at:
        join_date = target_user.joined_at
    elif user_data and user_data['joined_at']:
        join_date = user_data['joined_at']
    
    total_messages = stats.get_total_messages(target_user.id)
    server_messages = stats.get_total_messages(target_user.id, inter.guild.id) if server_stats else 0
    
    total_voice_seconds = stats.get_total_voice_time(target_user.id)
    server_voice_seconds = stats.get_total_voice_time(target_user.id, inter.guild.id) if server_stats else 0
    
    embed = disnake.Embed(
        title=f"Статистика {target_user.display_name}",
        color=disnake.Color.blue(),
        timestamp=datetime.now()
    )
    
    embed.set_thumbnail(url=target_user.display_avatar.url)
    
    if join_date:
        join_str = join_date.strftime("%d.%m.%Y %H:%M")
        days_on_server = (datetime.now().astimezone() - join_date).days
        
        embed.add_field(
            name="Присоединился к серверу",
            value=f"```{join_str}\n{days_on_server} дней на сервере```",
            inline=False
        )
    
    embed.add_field(name="ОБЩАЯ СТАТИСТИКА", value="="*30, inline=False)
    
    embed.add_field(name="Всего сообщений", value=f"```{total_messages}```", inline=True)
    
    if total_voice_seconds > 0:
        days, remainder = divmod(int(total_voice_seconds), 86400)
        hours, remainder = divmod(remainder, 3600)
        minutes, seconds = divmod(remainder, 60)
        
        voice_parts = []
        if days > 0:
            voice_parts.append(f"{days}д")
        if hours > 0:
            voice_parts.append(f"{hours}ч")
        if minutes > 0:
            voice_parts.append(f"{minutes}м")
        voice_parts.append(f"{seconds}с")
        total_voice_str = " ".join(voice_parts)
    else:
        total_voice_str = "0с"
    
    embed.add_field(name="Общий голосовой онлайн", value=f"```{total_voice_str}```", inline=True)
    
    embed.add_field(name="СТАТИСТИКА НА ЭТОМ СЕРВЕРЕ", value="="*30, inline=False)
    
    embed.add_field(name="Сообщений на сервере", value=f"```{server_messages}```", inline=True)
    
    if server_voice_seconds > 0:
        s_days, s_remainder = divmod(int(server_voice_seconds), 86400)
        s_hours, s_remainder = divmod(s_remainder, 3600)
        s_minutes, s_seconds = divmod(s_remainder, 60)
        
        server_voice_parts = []
        if s_days > 0:
            server_voice_parts.append(f"{s_days}д")
        if s_hours > 0:
            server_voice_parts.append(f"{s_hours}ч")
        if s_minutes > 0:
            server_voice_parts.append(f"{s_minutes}м")
        server_voice_parts.append(f"{s_seconds}с")
        server_voice_str = " ".join(server_voice_parts)
    else:
        server_voice_str = "0с"
    
    embed.add_field(name="Голосовой онлайн на сервере", value=f"```{server_voice_str}```", inline=True)
    
    if server_stats and server_stats['first_seen']:
        first_seen_str = server_stats['first_seen'].strftime("%d.%m.%Y %H:%M")
        days_since_first = (datetime.now() - server_stats['first_seen']).days
        
        last_seen_str = server_stats['last_seen'].strftime("%d.%m.%Y %H:%M") if server_stats['last_seen'] else "никогда"
        
        embed.add_field(
            name="Активность на сервере",
            value=f"```Первая активность: {first_seen_str}\nДней активности: {days_since_first}\nПоследняя активность: {last_seen_str}```",
            inline=False
        )
    
    if join_date and server_messages > 0:
        days_active = max((datetime.now().astimezone() - join_date).days, 1)
        avg_messages = server_messages / days_active
        
        embed.add_field(
            name="Средняя активность",
            value=f"```{avg_messages:.1f} сообщ./день```",
            inline=True
        )
    
    if user_data and user_data['last_active']:
        last_active_str = user_data['last_active'].strftime("%d.%m.%Y %H:%M")
        embed.add_field(
            name="Последняя общая активность",
            value=f"```{last_active_str}```",
            inline=True
        )
    
    if isinstance(target_user, disnake.Member) and target_user.top_role and target_user.top_role.name != "@everyone":
        embed.add_field(
            name="Роль на сервере",
            value=target_user.top_role.mention,
            inline=True
        )
    
    embed.set_footer(text=f"ID: {target_user.id} • Сервер: {inter.guild.name}")
    
    await inter.edit_original_response(embed=embed)

@bot.slash_command(name="статистикасервера", description="Показать статистику пользователя только на этом сервере")
async def server_only_stats(
    inter: disnake.ApplicationCommandInteraction,
    пользователь: disnake.Member = commands.Param(None, description="Пользователь")
):
    await inter.response.defer()
    
    target_user = пользователь or inter.author
    server_stats = stats.get_server_stats(target_user.id, inter.guild.id)
    
    if not server_stats:
        embed = disnake.Embed(
            title="Статистика на сервере",
            description=f"У {target_user.mention} пока нет статистики на сервере **{inter.guild.name}**.",
            color=disnake.Color.orange()
        )
        embed.set_thumbnail(url=target_user.display_avatar.url)
        await inter.edit_original_response(embed=embed)
        return
    
    join_date = None
    if isinstance(target_user, disnake.Member) and target_user.joined_at:
        join_date = target_user.joined_at
    elif stats.data.get(target_user.id) and stats.data[target_user.id]['joined_at']:
        join_date = stats.data[target_user.id]['joined_at']
    
    server_messages = server_stats['messages']
    server_voice_seconds = sum(server_stats['voice_time'].values())
    
    embed = disnake.Embed(
        title=f"Статистика {target_user.display_name} на сервере {inter.guild.name}",
        color=disnake.Color.green(),
        timestamp=datetime.now()
    )
    
    embed.set_thumbnail(url=target_user.display_avatar.url)
    
    if join_date:
        join_str = join_date.strftime("%d.%m.%Y %H:%M")
        days_on_server = (datetime.now().astimezone() - join_date).days
        
        embed.add_field(
            name="Присоединился",
            value=f"```{join_str}\n{days_on_server} дней на сервере```",
            inline=False
        )
    
    embed.add_field(name="Сообщений", value=f"```{server_messages}```", inline=True)
    
    if server_voice_seconds > 0:
        days, remainder = divmod(int(server_voice_seconds), 86400)
        hours, remainder = divmod(remainder, 3600)
        minutes, seconds = divmod(remainder, 60)
        
        voice_parts = []
        if days > 0:
            voice_parts.append(f"{days}д")
        if hours > 0:
            voice_parts.append(f"{hours}ч")
        if minutes > 0:
            voice_parts.append(f"{minutes}м")
        voice_parts.append(f"{seconds}с")
        voice_str = " ".join(voice_parts)
    else:
        voice_str = "0с"
    
    embed.add_field(name="Голосовой онлайн", value=f"```{voice_str}```", inline=True)
    
    if server_stats['voice_time']:
        channel_details = ""
        sorted_channels = sorted(
            server_stats['voice_time'].items(),
            key=lambda x: x[1],
            reverse=True
        )[:3]
        
        for channel_id, seconds in sorted_channels:
            channel = bot.get_channel(channel_id)
            channel_name = channel.name if channel else f"Канал {channel_id}"
            
            ch_hours, ch_remainder = divmod(int(seconds), 3600)
            ch_minutes, ch_seconds = divmod(ch_remainder, 60)
            
            time_parts = []
            if ch_hours > 0:
                time_parts.append(f"{ch_hours}ч")
            if ch_minutes > 0:
                time_parts.append(f"{ch_minutes}м")
            time_parts.append(f"{ch_seconds}с")
            
            channel_details += f"**#{channel_name}:** {' '.join(time_parts)}\n"
        
        if channel_details:
            embed.add_field(name="Топ каналов", value=channel_details, inline=False)
    
    if server_stats['first_seen']:
        first_seen_str = server_stats['first_seen'].strftime("%d.%m.%Y %H:%M")
        days_active = (datetime.now() - server_stats['first_seen']).days
        
        last_seen_str = server_stats['last_seen'].strftime("%d.%m.%Y %H:%M") if server_stats['last_seen'] else "никогда"
        
        embed.add_field(
            name="История активности",
            value=f"```Первая активность: {first_seen_str}\nДней активности: {days_active}\nПоследняя активность: {last_seen_str}```",
            inline=False
        )
    
    if join_date and server_messages > 0:
        days_since_join = max((datetime.now().astimezone() - join_date).days, 1)
        avg_messages = server_messages / days_since_join
        
        embed.add_field(
            name="Средняя активность",
            value=f"```{avg_messages:.1f} сообщ./день```",
            inline=True
        )
    
    user_data = stats.get_user_stats(target_user.id)
    if user_data and user_data['messages'] > 0:
        percentage = (server_messages / user_data['messages'] * 100) if user_data['messages'] > 0 else 0
        embed.add_field(
            name="От общей статистики",
            value=f"```{percentage:.1f}% сообщений на этом сервере```",
            inline=True
        )
    
    embed.set_footer(text=f"ID: {target_user.id} • Только статистика этого сервера")
    
    await inter.edit_original_response(embed=embed)

@bot.slash_command(name="топ", description="Топ пользователей")
async def top_stats(
    inter: disnake.ApplicationCommandInteraction,
    тип: str = commands.Param(choices=["сообщения", "голос", "активные", "сообщениясервера", "голоссервера"], description="Тип топа"),
    сервер: bool = commands.Param(False, description="Показывать только статистику этого сервера")
):
    await inter.response.defer()
    
    guild_id = inter.guild.id if сервер else None
    
    if тип in ["сообщения", "сообщениясервера"]:
        top_users = stats.get_top_messages(15, guild_id)
        title = "Топ по сообщениям"
        if сервер:
            title += f" на сервере {inter.guild.name}"
        color = disnake.Color.gold()
        
        description = ""
        for i, (user_id, count) in enumerate(top_users, 1):
            try:
                user = await inter.guild.fetch_member(user_id)
                mention = user.mention
                name = user.display_name
            except:
                user_data = stats.get_user_stats(user_id)
                name = user_data.get('display_name', f'Пользователь {user_id}') if user_data else f'Пользователь {user_id}'
                mention = f"`{name}`"
            
            medal = ""
            if i == 1: medal = "🥇 "
            elif i == 2: medal = "🥈 "
            elif i == 3: medal = "🥉 "
            
            description += f"{medal}**{i}.** {mention} — `{count}` сообщ.\n"
    
    elif тип in ["голос", "голоссервера"]:
        top_users = stats.get_top_voice(15, guild_id)
        title = "Топ по голосовому онлайну"
        if сервер:
            title += f" на сервере {inter.guild.name}"
        color = disnake.Color.green()
        
        description = ""
        for i, (user_id, seconds) in enumerate(top_users, 1):
            try:
                user = await inter.guild.fetch_member(user_id)
                mention = user.mention
                name = user.display_name
            except:
                user_data = stats.get_user_stats(user_id)
                name = user_data.get('display_name', f'Пользователь {user_id}') if user_data else f'Пользователь {user_id}'
                mention = f"`{name}`"
            
            hours, remainder = divmod(int(seconds), 3600)
            minutes, secs = divmod(remainder, 60)
            
            time_str = []
            if hours > 0:
                time_str.append(f"{hours}ч")
            if minutes > 0:
                time_str.append(f"{minutes}м")
            time_str.append(f"{secs}с")
            
            medal = ""
            if i == 1: medal = "🥇 "
            elif i == 2: medal = "🥈 "
            elif i == 3: medal = "🥉 "
            
            description += f"{medal}**{i}.** {mention} — `{' '.join(time_str)}`\n"
    
    else:
        active_users = []
        for user_id, data in stats.data.items():
            if data['last_active']:
                active_users.append((user_id, data['last_active']))
        
        active_users.sort(key=lambda x: x[1], reverse=True)
        active_users = active_users[:15]
        
        title = "Самые активные"
        color = disnake.Color.purple()
        
        description = ""
        for i, (user_id, last_active) in enumerate(active_users, 1):
            try:
                user = await inter.guild.fetch_member(user_id)
                mention = user.mention
                name = user.display_name
            except:
                user_data = stats.get_user_stats(user_id)
                name = user_data.get('display_name', f'Пользователь {user_id}') if user_data else f'Пользователь {user_id}'
                mention = f"`{name}`"
            
            time_ago = datetime.now() - last_active
            if time_ago.days > 0:
                ago = f"{time_ago.days} д. назад"
            elif time_ago.seconds > 3600:
                ago = f"{time_ago.seconds // 3600} ч. назад"
            elif time_ago.seconds > 60:
                ago = f"{time_ago.seconds // 60} мин. назад"
            else:
                ago = "только что"
            
            medal = ""
            if i == 1: medal = "🥇 "
            elif i == 2: medal = "🥈 "
            elif i == 3: medal = "🥉 "
            
            description += f"{medal}**{i}.** {mention} — `{ago}`\n"
    
    if not description:
        description = "Статистика пока отсутствует"
        if сервер:
            description += " на этом сервере"
    
    embed = disnake.Embed(
        title=title,
        description=description,
        color=color
    )
    
    if сервер:
        embed.set_footer(text=f"Только статистика сервера {inter.guild.name}")
    else:
        embed.set_footer(text=f"Общая статистика • Всего пользователей: {len(stats.data)}")
    
    await inter.edit_original_response(embed=embed)

@bot.slash_command(name="моястата", description="Моя статистика")
async def my_stats(inter: disnake.ApplicationCommandInteraction):
    await user_stats(inter, inter.author)

@bot.slash_command(name="моястатасервера", description="Моя статистика на этом сервере")
async def my_server_stats(inter: disnake.ApplicationCommandInteraction):
    await server_only_stats(inter, inter.author)

@bot.slash_command(name="статасервера", description="Общая статистика сервера")
async def server_stats_cmd(inter: disnake.ApplicationCommandInteraction):
    await inter.response.defer()
    
    guild = inter.guild
    
    total_messages = 0
    total_voice = 0.0
    active_users = 0
    
    for user_data in stats.data.values():
        server_stats = user_data['server_stats'].get(guild.id)
        if server_stats:
            total_messages += server_stats['messages']
            total_voice += sum(server_stats['voice_time'].values())
            if server_stats['messages'] > 0 or sum(server_stats['voice_time'].values()) > 0:
                active_users += 1
    
    embed = disnake.Embed(
        title=f"Статистика сервера {guild.name}",
        color=disnake.Color.dark_theme(),
        timestamp=datetime.now()
    )
    
    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)
    
    embed.add_field(
        name="Участники", 
        value=f"```Всего: {guild.member_count}\nАктивных: {active_users}```", 
        inline=True
    )
    
    embed.add_field(
        name="Сообщения", 
        value=f"```{total_messages}```", 
        inline=True
    )
    
    voice_hours = total_voice / 3600
    embed.add_field(
        name="Голосовой онлайн", 
        value=f"```{voice_hours:.1f} часов```", 
        inline=True
    )
    
    if active_users > 0:
        top_users = stats.get_top_messages(1, guild.id)
        if top_users:
            user_id, msg_count = top_users[0]
            try:
                user = await guild.fetch_member(user_id)
                user_mention = user.mention
            except:
                user_data = stats.get_user_stats(user_id)
                user_name = user_data.get('display_name', f'Пользователь {user_id}') if user_data else f'Пользователь {user_id}'
                user_mention = f"`{user_name}`"
            
            percentage = (msg_count / total_messages * 100) if total_messages > 0 else 0
            embed.add_field(
                name="Самый активный", 
                value=f"{user_mention}\n`{msg_count} сообщ. ({percentage:.1f}%)`", 
                inline=True
            )
    
    text_channels = len(guild.text_channels)
    voice_channels = len(guild.voice_channels)
    embed.add_field(
        name="Каналы", 
        value=f"```Текстовые: {text_channels}\nГолосовые: {voice_channels}```", 
        inline=True
    )
    
    if guild.created_at:
        created_str = guild.created_at.strftime("%d.%m.%Y")
        days_old = (datetime.now().astimezone() - guild.created_at).days
        embed.add_field(
            name="Сервер создан", 
            value=f"```{created_str}\n{days_old} дней назад```", 
            inline=True
        )
    
    embed.set_footer(
        text=f"ID: {guild.id} • Данные обновляются автоматически",
        icon_url=bot.user.display_avatar.url
    )
    
    await inter.edit_original_response(embed=embed)

@bot.slash_command(name="помощь", description="Помощь по командам")
async def help_command(inter: disnake.ApplicationCommandInteraction):
    embed = disnake.Embed(
        title="Команды бота статистики",
        description="Бот отслеживает статистику сообщений и голосовой активности.",
        color=disnake.Color.blurple()
    )
    
    embed.add_field(
        name="Основные команды",
        value=(
            "`/статистика [пользователь]` - Общая статистика + статистика на сервере\n"
            "`/статистикасервера [пользователь]` - Только статистика на этом сервере\n"
            "`/моястата` - Ваша общая статистика\n"
            "`/моястатасервера` - Ваша статистика на этом сервере\n"
            "`/топ <тип> [сервер]` - Топ пользователей\n"
            "`/статасервера` - Общая статистика сервера\n"
            "`/помощь` - Эта справка"
        ),
        inline=False
    )
    
    embed.add_field(
        name="Типы для команды `/топ`",
        value=(
            "• `сообщения` - общие сообщения\n"
            "• `голос` - общий голосовой онлайн\n"
            "• `активные` - последняя активность\n"
            "• `сообщениясервера` - сообщения на сервере\n"
            "• `голоссервера` - голосовой онлайн на сервере"
        ),
        inline=False
    )
    
    embed.add_field(
        name="Параметр 'сервер' в `/топ`",
        value="Поставьте `Да`, чтобы показать топ только для этого сервера",
        inline=False
    )
    
    embed.add_field(
        name="О системе",
        value=(
            "• Статистика сохраняется в файл `stats.json`\n"
            "• Автосохранение каждые 5 минут\n"
            "• Отслеживаются сообщения и голосовая активность\n"
            "• Сохраняется отдельная статистика для каждого сервера"
        ),
        inline=False
    )
    
    embed.set_footer(text="Бот запущен • Версия 2.0")
    
    await inter.response.send_message(embed=embed, ephemeral=True)

if __name__ == "__main__":
    print("=" * 50)
    print("БОТ СТАТИСТИКИ ДЛЯ DISCORD")
    print("=" * 50)
    
    if TOKEN == "ТОКЕН_БОТА":
        print("ОШИБКА: Неверный токен")
        print("Получите токен: Discord Developer Portal → Ваше приложение → Bot → Reset Token")
        exit(1)
    
    print(f"Файл статистики: {STATS_FILE}")
    print("=" * 50)
    print("Запуск бота...")
    
    try:
        bot.run(TOKEN)
    except disnake.LoginFailure:
        print("ОШИБКА: Неверный токен бота!")
        print("Убедитесь, что токен правильный и бот включен в Developer Portal")
    except Exception as e:
        print(f"ОШИБКА: {type(e).__name__}: {e}")