"""
Управление базой данных заявок на вайтлист
"""
import aiosqlite
import asyncio
from datetime import datetime
from typing import Optional, List, Dict, Any
from config import DATABASE_PATH


class ApplicationDatabase:
    """Класс для работы с базой данных заявок"""
    
    def __init__(self, db_path: str = DATABASE_PATH):
        """
        Инициализация базы данных
        
        Args:
            db_path: Путь к файлу базы данных
        """
        self.db_path = db_path
    
    async def init_database(self):
        """Создание таблиц базы данных"""
        async with aiosqlite.connect(self.db_path) as db:
            # Таблица заявок
            await db.execute("""
                CREATE TABLE IF NOT EXISTS applications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    discord_user_id INTEGER NOT NULL,
                    discord_username TEXT NOT NULL,
                    minecraft_nickname TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    created_at TEXT NOT NULL,
                    reviewed_at TEXT,
                    reviewed_by INTEGER,
                    reviewer_username TEXT,
                    message_id INTEGER,
                    UNIQUE(discord_user_id, status)
                )
            """)
            
            # Индексы для быстрого поиска
            await db.execute("""
                CREATE INDEX IF NOT EXISTS idx_discord_user_id 
                ON applications(discord_user_id)
            """)
            
            await db.execute("""
                CREATE INDEX IF NOT EXISTS idx_status 
                ON applications(status)
            """)
            
            await db.execute("""
                CREATE INDEX IF NOT EXISTS idx_minecraft_nickname 
                ON applications(minecraft_nickname)
            """)
            
            await db.commit()
            print("✅ База данных инициализирована")
    
    async def create_application(
        self,
        discord_user_id: int,
        discord_username: str,
        minecraft_nickname: str,
        message_id: Optional[int] = None
    ) -> int:
        """
        Создание новой заявки
        
        Args:
            discord_user_id: ID пользователя Discord
            discord_username: Имя пользователя Discord
            minecraft_nickname: Minecraft никнейм
            message_id: ID сообщения с заявкой
        
        Returns:
            ID созданной заявки
        """
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""
                INSERT INTO applications 
                (discord_user_id, discord_username, minecraft_nickname, status, created_at, message_id)
                VALUES (?, ?, ?, 'pending', ?, ?)
            """, (discord_user_id, discord_username, minecraft_nickname, 
                  datetime.now().isoformat(), message_id))
            
            await db.commit()
            return cursor.lastrowid
    
    async def has_pending_application(self, discord_user_id: int) -> bool:
        """
        Проверка наличия активной (ожидающей) заявки у пользователя
        
        Args:
            discord_user_id: ID пользователя Discord
        
        Returns:
            True если есть активная заявка, False если нет
        """
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("""
                SELECT id FROM applications 
                WHERE discord_user_id = ? AND status = 'pending'
            """, (discord_user_id,))
            
            result = await cursor.fetchone()
            return result is not None
    
    async def get_application_by_message(self, message_id: int) -> Optional[Dict[str, Any]]:
        """
        Получение заявки по ID сообщения
        
        Args:
            message_id: ID сообщения
        
        Returns:
            Словарь с данными заявки или None
        """
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("""
                SELECT * FROM applications WHERE message_id = ?
            """, (message_id,))
            
            row = await cursor.fetchone()
            if row:
                return dict(row)
            return None
    
    async def update_application_status(
        self,
        application_id: int,
        status: str,
        reviewed_by: int,
        reviewer_username: str
    ):
        """
        Обновление статуса заявки
        
        Args:
            application_id: ID заявки
            status: Новый статус ('approved' или 'rejected')
            reviewed_by: ID рассматривающего администратора
            reviewer_username: Имя рассматривающего администратора
        """
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                UPDATE applications 
                SET status = ?, reviewed_at = ?, reviewed_by = ?, reviewer_username = ?
                WHERE id = ?
            """, (status, datetime.now().isoformat(), reviewed_by, 
                  reviewer_username, application_id))
            
            await db.commit()
    
    async def get_application(self, application_id: int) -> Optional[Dict[str, Any]]:
        """
        Получение заявки по ID
        
        Args:
            application_id: ID заявки
        
        Returns:
            Словарь с данными заявки или None
        """
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("""
                SELECT * FROM applications WHERE id = ?
            """, (application_id,))
            
            row = await cursor.fetchone()
            if row:
                return dict(row)
            return None
    
    async def get_user_applications(self, discord_user_id: int) -> List[Dict[str, Any]]:
        """
        Получение всех заявок пользователя
        
        Args:
            discord_user_id: ID пользователя Discord
        
        Returns:
            Список заявок
        """
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("""
                SELECT * FROM applications 
                WHERE discord_user_id = ?
                ORDER BY created_at DESC
            """, (discord_user_id,))
            
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]
    
    async def get_pending_applications(self) -> List[Dict[str, Any]]:
        """
        Получение всех ожидающих заявок
        
        Returns:
            Список ожидающих заявок
        """
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("""
                SELECT * FROM applications 
                WHERE status = 'pending'
                ORDER BY created_at ASC
            """)
            
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]
    
    async def get_statistics(self) -> Dict[str, int]:
        """
        Получение статистики по заявкам
        
        Returns:
            Словарь со статистикой
        """
        async with aiosqlite.connect(self.db_path) as db:
            # Общее количество заявок
            cursor = await db.execute("SELECT COUNT(*) FROM applications")
            total = (await cursor.fetchone())[0]
            
            # Ожидающие
            cursor = await db.execute(
                "SELECT COUNT(*) FROM applications WHERE status = 'pending'"
            )
            pending = (await cursor.fetchone())[0]
            
            # Одобренные
            cursor = await db.execute(
                "SELECT COUNT(*) FROM applications WHERE status = 'approved'"
            )
            approved = (await cursor.fetchone())[0]
            
            # Отклоненные
            cursor = await db.execute(
                "SELECT COUNT(*) FROM applications WHERE status = 'rejected'"
            )
            rejected = (await cursor.fetchone())[0]
            
            return {
                'total': total,
                'pending': pending,
                'approved': approved,
                'rejected': rejected
            }
    
    async def is_nickname_in_use(self, minecraft_nickname: str) -> bool:
        """
        Проверка, используется ли уже никнейм в одобренной заявке
        
        Args:
            minecraft_nickname: Minecraft никнейм
        
        Returns:
            True если никнейм уже используется, False если нет
        """
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("""
                SELECT id FROM applications 
                WHERE LOWER(minecraft_nickname) = LOWER(?) AND status = 'approved'
            """, (minecraft_nickname,))
            
            result = await cursor.fetchone()
            return result is not None


# Тестирование базы данных
async def test_database():
    """Тестовая функция для проверки работы базы данных"""
    db = ApplicationDatabase("test_applications.db")
    
    print("Инициализация базы данных...")
    await db.init_database()
    
    print("\nСоздание тестовой заявки...")
    app_id = await db.create_application(
        discord_user_id=123456789,
        discord_username="TestUser",
        minecraft_nickname="Steve123"
    )
    print(f"Создана заявка с ID: {app_id}")
    
    print("\nПроверка наличия активной заявки...")
    has_pending = await db.has_pending_application(123456789)
    print(f"Есть активная заявка: {has_pending}")
    
    print("\nПолучение статистики...")
    stats = await db.get_statistics()
    print(f"Статистика: {stats}")
    
    print("\n✅ Тест завершен успешно!")


if __name__ == '__main__':
    asyncio.run(test_database())

