"""
Discord бот для системы вайтлиста Minecraft сервера
"""
import discord
from discord import app_commands
from discord.ui import Button, View, Modal, TextInput
from typing import Optional
import asyncio
from datetime import datetime

# Импорт наших модулей
from config import (
    DISCORD_TOKEN,
    GUILD_ID,
    APPLICATION_CHANNEL_ID,
    ADMIN_ROLE_ID,
    COLOR_PENDING,
    COLOR_APPROVED,
    COLOR_REJECTED,
    COLOR_ERROR,
    get_message,
    validate_config
)
from database import ApplicationDatabase
from validators import validate_minecraft_nickname
from whitelist_manager import WhitelistManager


# Инициализация
db = ApplicationDatabase()
whitelist = WhitelistManager()


class WhitelistApplicationModal(Modal, title='Заявка на вайтлист'):
    """Модальная форма для подачи заявки"""
    
    nickname = TextInput(
        label=get_message('modal_nickname_label'),
        placeholder=get_message('modal_nickname_placeholder'),
        required=True,
        min_length=3,
        max_length=16
    )
    
    def __init__(self):
        super().__init__()
    
    async def on_submit(self, interaction: discord.Interaction):
        """Обработка отправки формы"""
        nickname = self.nickname.value.strip()
        
        # Валидация никнейма
        is_valid, error_message = validate_minecraft_nickname(nickname)
        
        if not is_valid:
            await interaction.response.send_message(
                f"{get_message('error_invalid_nickname')}\n\n**Ошибка:** {error_message}",
                ephemeral=True
            )
            return
        
        # Проверка существующей заявки
        has_pending = await db.has_pending_application(interaction.user.id)
        if has_pending:
            await interaction.response.send_message(
                get_message('error_already_applied'),
                ephemeral=True
            )
            return
        
        # Проверка наличия в вайтлисте
        is_whitelisted = await whitelist.is_in_whitelist(nickname)
        if is_whitelisted:
            await interaction.response.send_message(
                get_message('error_whitelist_exists'),
                ephemeral=True
            )
            return
        
        # Проверка использования никнейма в других заявках
        nickname_in_use = await db.is_nickname_in_use(nickname)
        if nickname_in_use:
            await interaction.response.send_message(
                f"❌ Этот никнейм уже используется в другой одобренной заявке!",
                ephemeral=True
            )
            return
        
        # Отправляем подтверждение пользователю
        await interaction.response.send_message(
            get_message('success_applied'),
            ephemeral=True
        )
        
        # Создаем embed для канала заявок
        embed = discord.Embed(
            title=get_message('application_title'),
            color=COLOR_PENDING,
            timestamp=datetime.now()
        )
        
        embed.add_field(
            name=get_message('application_user'),
            value=f"{interaction.user.mention} ({interaction.user.name})",
            inline=False
        )
        
        embed.add_field(
            name=get_message('application_nickname'),
            value=f"**{nickname}**",
            inline=False
        )
        
        embed.add_field(
            name=get_message('application_status'),
            value=get_message('status_pending'),
            inline=False
        )
        
        embed.set_footer(text=f"User ID: {interaction.user.id}")
        
        # Создаем кнопки для администраторов
        view = ApplicationReviewView(interaction.user.id, nickname)
        
        # Отправляем в канал заявок
        channel = interaction.client.get_channel(APPLICATION_CHANNEL_ID)
        if channel:
            message = await channel.send(embed=embed, view=view)
            
            # Сохраняем заявку в базу данных
            await db.create_application(
                discord_user_id=interaction.user.id,
                discord_username=interaction.user.name,
                minecraft_nickname=nickname,
                message_id=message.id
            )


class ApplicationReviewView(View):
    """Кнопки для рассмотрения заявки администраторами"""
    
    def __init__(self, applicant_id: int, nickname: str):
        super().__init__(timeout=None)
        self.applicant_id = applicant_id
        self.nickname = nickname
    
    @discord.ui.button(
        label=get_message('button_approve'),
        style=discord.ButtonStyle.success,
        custom_id="approve_application"
    )
    async def approve_button(
        self, 
        interaction: discord.Interaction, 
        button: Button
    ):
        """Обработка одобрения заявки"""
        # Проверка прав администратора
        if not any(role.id == ADMIN_ROLE_ID for role in interaction.user.roles):
            await interaction.response.send_message(
                "❌ У вас нет прав для рассмотрения заявок!",
                ephemeral=True
            )
            return
        
        # Получаем заявку из базы данных
        application = await db.get_application_by_message(interaction.message.id)
        
        if not application:
            await interaction.response.send_message(
                "❌ Заявка не найдена в базе данных!",
                ephemeral=True
            )
            return
        
        if application['status'] != 'pending':
            await interaction.response.send_message(
                f"❌ Эта заявка уже была рассмотрена!",
                ephemeral=True
            )
            return
        
        # Добавляем игрока в вайтлист
        success = await whitelist.add_player(application['minecraft_nickname'])
        
        if not success:
            await interaction.response.send_message(
                "❌ Ошибка добавления игрока в вайтлист!",
                ephemeral=True
            )
            return
        
        # Обновляем статус в базе данных
        await db.update_application_status(
            application_id=application['id'],
            status='approved',
            reviewed_by=interaction.user.id,
            reviewer_username=interaction.user.name
        )
        
        # Обновляем embed сообщение
        embed = interaction.message.embeds[0]
        embed.color = COLOR_APPROVED
        
        # Обновляем поле статуса
        for i, field in enumerate(embed.fields):
            if field.name == get_message('application_status'):
                embed.set_field_at(
                    i,
                    name=get_message('application_status'),
                    value=get_message('status_approved'),
                    inline=False
                )
        
        # Добавляем информацию о рассмотревшем
        embed.add_field(
            name=get_message('reviewer'),
            value=f"{interaction.user.mention}",
            inline=False
        )
        
        embed.timestamp = datetime.now()
        
        # Отключаем кнопки
        for item in self.children:
            item.disabled = True
        
        await interaction.response.edit_message(embed=embed, view=self)
        
        # Отправляем уведомление пользователю
        try:
            applicant = await interaction.client.fetch_user(application['discord_user_id'])
            await applicant.send(
                get_message('success_approved', nickname=application['minecraft_nickname'])
            )
            
            # Изменяем никнейм в Discord
            try:
                guild = interaction.guild
                member = await guild.fetch_member(application['discord_user_id'])
                await member.edit(nick=application['minecraft_nickname'])
                print(f"✅ Никнейм пользователя {member.name} изменен на {application['minecraft_nickname']}")
            except discord.Forbidden:
                print(f"⚠️ Нет прав для изменения никнейма пользователя {applicant.name}")
            except Exception as e:
                print(f"❌ Ошибка изменения никнейма: {e}")
                
        except Exception as e:
            print(f"⚠️ Не удалось отправить уведомление пользователю: {e}")
    
    @discord.ui.button(
        label=get_message('button_reject'),
        style=discord.ButtonStyle.danger,
        custom_id="reject_application"
    )
    async def reject_button(
        self, 
        interaction: discord.Interaction, 
        button: Button
    ):
        """Обработка отклонения заявки"""
        # Проверка прав администратора
        if not any(role.id == ADMIN_ROLE_ID for role in interaction.user.roles):
            await interaction.response.send_message(
                "❌ У вас нет прав для рассмотрения заявок!",
                ephemeral=True
            )
            return
        
        # Получаем заявку из базы данных
        application = await db.get_application_by_message(interaction.message.id)
        
        if not application:
            await interaction.response.send_message(
                "❌ Заявка не найдена в базе данных!",
                ephemeral=True
            )
            return
        
        if application['status'] != 'pending':
            await interaction.response.send_message(
                f"❌ Эта заявка уже была рассмотрена!",
                ephemeral=True
            )
            return
        
        # Обновляем статус в базе данных
        await db.update_application_status(
            application_id=application['id'],
            status='rejected',
            reviewed_by=interaction.user.id,
            reviewer_username=interaction.user.name
        )
        
        # Обновляем embed сообщение
        embed = interaction.message.embeds[0]
        embed.color = COLOR_REJECTED
        
        # Обновляем поле статуса
        for i, field in enumerate(embed.fields):
            if field.name == get_message('application_status'):
                embed.set_field_at(
                    i,
                    name=get_message('application_status'),
                    value=get_message('status_rejected'),
                    inline=False
                )
        
        # Добавляем информацию о рассмотревшем
        embed.add_field(
            name=get_message('reviewer'),
            value=f"{interaction.user.mention}",
            inline=False
        )
        
        embed.timestamp = datetime.now()
        
        # Отключаем кнопки
        for item in self.children:
            item.disabled = True
        
        await interaction.response.edit_message(embed=embed, view=self)
        
        # Отправляем уведомление пользователю
        try:
            applicant = await interaction.client.fetch_user(application['discord_user_id'])
            await applicant.send(get_message('success_rejected'))
        except Exception as e:
            print(f"⚠️ Не удалось отправить уведомление пользователю: {e}")


class ApplyButtonView(View):
    """Кнопка для подачи заявки"""
    
    def __init__(self):
        super().__init__(timeout=None)
    
    @discord.ui.button(
        label=get_message('button_apply'),
        style=discord.ButtonStyle.primary,
        custom_id="apply_whitelist"
    )
    async def apply_button(
        self, 
        interaction: discord.Interaction, 
        button: Button
    ):
        """Открытие модальной формы для подачи заявки"""
        modal = WhitelistApplicationModal()
        await interaction.response.send_modal(modal)


class WhitelistBot(discord.Client):
    """Основной класс бота"""
    
    def __init__(self):
        intents = discord.Intents.default()
        intents.members = True
        intents.message_content = True
        
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)
    
    async def setup_hook(self):
        """Инициализация бота"""
        # Инициализация базы данных
        await db.init_database()
        
        # Регистрация persistent views
        self.add_view(ApplyButtonView())
        self.add_view(ApplicationReviewView(0, ""))
        
        # Синхронизация команд
        guild = discord.Object(id=GUILD_ID)
        self.tree.copy_global_to(guild=guild)
        await self.tree.sync(guild=guild)
        
        print("✅ Команды синхронизированы")
    
    async def on_ready(self):
        """Событие готовности бота"""
        print(f'🤖 Бот запущен как {self.user}')
        print(f'📊 Подключен к {len(self.guilds)} серверу(ам)')
        
        # Установка статуса
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name="заявки на вайтлист"
            )
        )


# Создание экземпляра бота
bot = WhitelistBot()


@bot.tree.command(
    name="setup",
    description="Создать кнопку для подачи заявки в текущем канале"
)
@app_commands.default_permissions(administrator=True)
async def setup_command(interaction: discord.Interaction):
    """Команда для создания кнопки подачи заявки"""
    embed = discord.Embed(
        title="🎮 Заявка на вайтлист сервера",
        description=(
            "Добро пожаловать на наш Minecraft сервер!\n\n"
            "Для получения доступа к серверу необходимо подать заявку на вайтлист.\n"
            "Нажмите кнопку ниже и укажите ваш игровой никнейм.\n\n"
            "**Требования к никнейму:**\n"
            "• От 3 до 16 символов\n"
            "• Только латинские буквы, цифры и подчеркивание\n"
            "• Не должен быть запрещенным словом\n\n"
            "После одобрения заявки вы сможете зайти на сервер!"
        ),
        color=0x00AAFF
    )
    
    embed.set_footer(text="Заявки рассматриваются администрацией в течение 24 часов")
    
    view = ApplyButtonView()
    
    await interaction.response.send_message(
        "✅ Кнопка создана!",
        ephemeral=True
    )
    
    await interaction.channel.send(embed=embed, view=view)


@bot.tree.command(
    name="stats",
    description="Показать статистику заявок"
)
@app_commands.default_permissions(administrator=True)
async def stats_command(interaction: discord.Interaction):
    """Команда для просмотра статистики"""
    stats = await db.get_statistics()
    whitelist_count = await whitelist.get_whitelist_count()
    
    embed = discord.Embed(
        title="📊 Статистика заявок",
        color=0x00AAFF,
        timestamp=datetime.now()
    )
    
    embed.add_field(
        name="📋 Всего заявок",
        value=str(stats['total']),
        inline=True
    )
    
    embed.add_field(
        name="⏳ Ожидают",
        value=str(stats['pending']),
        inline=True
    )
    
    embed.add_field(
        name="✅ Одобрено",
        value=str(stats['approved']),
        inline=True
    )
    
    embed.add_field(
        name="❌ Отклонено",
        value=str(stats['rejected']),
        inline=True
    )
    
    embed.add_field(
        name="🎮 В вайтлисте",
        value=str(whitelist_count),
        inline=True
    )
    
    # Вычисляем процент одобрения
    if stats['total'] > 0:
        approval_rate = (stats['approved'] / stats['total']) * 100
        embed.add_field(
            name="📈 Процент одобрения",
            value=f"{approval_rate:.1f}%",
            inline=True
        )
    
    await interaction.response.send_message(embed=embed)


@bot.tree.command(
    name="check",
    description="Проверить статус заявки пользователя"
)
@app_commands.describe(user="Пользователь для проверки")
async def check_command(
    interaction: discord.Interaction,
    user: Optional[discord.Member] = None
):
    """Команда для проверки статуса заявки"""
    target_user = user if user else interaction.user
    
    applications = await db.get_user_applications(target_user.id)
    
    if not applications:
        await interaction.response.send_message(
            f"У пользователя {target_user.mention} нет заявок.",
            ephemeral=True
        )
        return
    
    embed = discord.Embed(
        title=f"📋 Заявки пользователя {target_user.name}",
        color=0x00AAFF
    )
    
    for app in applications[:5]:  # Показываем последние 5
        status_emoji = {
            'pending': '⏳',
            'approved': '✅',
            'rejected': '❌'
        }.get(app['status'], '❓')
        
        status_text = {
            'pending': 'Ожидает',
            'approved': 'Одобрено',
            'rejected': 'Отклонено'
        }.get(app['status'], 'Неизвестно')
        
        created = datetime.fromisoformat(app['created_at'])
        
        field_value = f"**Статус:** {status_emoji} {status_text}\n"
        field_value += f"**Дата:** {created.strftime('%d.%m.%Y %H:%M')}\n"
        
        if app['reviewed_by']:
            field_value += f"**Рассмотрел:** {app['reviewer_username']}\n"
        
        embed.add_field(
            name=f"🎮 {app['minecraft_nickname']}",
            value=field_value,
            inline=False
        )
    
    await interaction.response.send_message(embed=embed, ephemeral=True)


# Запуск бота
if __name__ == '__main__':
    try:
        # Проверка конфигурации
        validate_config()
        
        print("🚀 Запуск бота...")
        bot.run(DISCORD_TOKEN)
        
    except ValueError as e:
        print(f"❌ Ошибка конфигурации: {e}")
    except Exception as e:
        print(f"❌ Ошибка запуска бота: {e}")

