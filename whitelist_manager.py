"""
Управление файлом whitelist.json Minecraft сервера
"""
import json
import aiohttp
import asyncio
from pathlib import Path
from typing import Optional, List, Dict
from datetime import datetime
from config import WHITELIST_PATH


class WhitelistManager:
    """Класс для работы с whitelist.json"""
    
    def __init__(self, whitelist_path: str = WHITELIST_PATH):
        """
        Инициализация менеджера вайтлиста
        
        Args:
            whitelist_path: Путь к файлу whitelist.json
        """
        self.whitelist_path = Path(whitelist_path)
        self.mojang_api_url = "https://api.mojang.com/users/profiles/minecraft/{}"
    
    async def load_whitelist(self) -> List[Dict[str, str]]:
        """
        Загрузка вайтлиста из файла
        
        Returns:
            Список игроков в вайтлисте
        """
        try:
            if not self.whitelist_path.exists():
                # Создаем пустой файл если его нет
                await self.save_whitelist([])
                return []
            
            with open(self.whitelist_path, 'r', encoding='utf-8') as f:
                whitelist = json.load(f)
            
            return whitelist
        except json.JSONDecodeError:
            print(f"⚠️ Ошибка чтения {self.whitelist_path}. Создаем новый файл.")
            await self.save_whitelist([])
            return []
        except Exception as e:
            print(f"❌ Ошибка загрузки вайтлиста: {e}")
            return []
    
    async def save_whitelist(self, whitelist: List[Dict[str, str]]):
        """
        Сохранение вайтлиста в файл
        
        Args:
            whitelist: Список игроков для сохранения
        """
        try:
            # Создаем резервную копию
            await self.create_backup()
            
            # Сохраняем новый вайтлист
            with open(self.whitelist_path, 'w', encoding='utf-8') as f:
                json.dump(whitelist, f, indent=2, ensure_ascii=False)
            
            print(f"✅ Вайтлист сохранен: {self.whitelist_path}")
        except Exception as e:
            print(f"❌ Ошибка сохранения вайтлиста: {e}")
            raise
    
    async def create_backup(self):
        """Создание резервной копии вайтлиста"""
        try:
            if self.whitelist_path.exists():
                backup_path = self.whitelist_path.with_suffix(
                    f'.backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
                )
                
                with open(self.whitelist_path, 'r', encoding='utf-8') as src:
                    content = src.read()
                
                with open(backup_path, 'w', encoding='utf-8') as dst:
                    dst.write(content)
                
                print(f"💾 Создана резервная копия: {backup_path}")
        except Exception as e:
            print(f"⚠️ Не удалось создать резервную копию: {e}")
    
    async def get_uuid_from_mojang(self, nickname: str) -> Optional[str]:
        """
        Получение UUID игрока через Mojang API
        
        Args:
            nickname: Minecraft никнейм
        
        Returns:
            UUID игрока или None если не найден
        """
        try:
            url = self.mojang_api_url.format(nickname)
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        uuid = data.get('id')
                        
                        if uuid:
                            # Форматируем UUID с дефисами
                            formatted_uuid = f"{uuid[:8]}-{uuid[8:12]}-{uuid[12:16]}-{uuid[16:20]}-{uuid[20:]}"
                            return formatted_uuid
                    elif response.status == 204:
                        # Игрок не найден
                        print(f"⚠️ Игрок {nickname} не найден в базе Mojang")
                        return None
                    else:
                        print(f"⚠️ Mojang API вернул статус {response.status}")
                        return None
        except Exception as e:
            print(f"❌ Ошибка запроса к Mojang API: {e}")
            return None
    
    async def is_in_whitelist(self, nickname: str) -> bool:
        """
        Проверка наличия игрока в вайтлисте
        
        Args:
            nickname: Minecraft никнейм
        
        Returns:
            True если игрок в вайтлисте, False если нет
        """
        whitelist = await self.load_whitelist()
        
        for player in whitelist:
            if player.get('name', '').lower() == nickname.lower():
                return True
        
        return False
    
    async def add_player(self, nickname: str, uuid: Optional[str] = None) -> bool:
        """
        Добавление игрока в вайтлист
        
        Args:
            nickname: Minecraft никнейм
            uuid: UUID игрока (если None, будет получен через API)
        
        Returns:
            True если успешно добавлен, False если ошибка
        """
        try:
            # Загружаем текущий вайтлист
            whitelist = await self.load_whitelist()
            
            # Проверяем, не добавлен ли уже игрок
            if await self.is_in_whitelist(nickname):
                print(f"⚠️ Игрок {nickname} уже в вайтлисте")
                return True
            
            # Получаем UUID если не предоставлен
            if uuid is None:
                uuid = await self.get_uuid_from_mojang(nickname)
                
                # Если не удалось получить UUID, используем пустое значение
                # (для offline-mode серверов)
                if uuid is None:
                    print(f"⚠️ Не удалось получить UUID для {nickname}, используем пустое значение")
                    uuid = "00000000-0000-0000-0000-000000000000"
            
            # Добавляем игрока
            player_entry = {
                "uuid": uuid,
                "name": nickname
            }
            
            whitelist.append(player_entry)
            
            # Сохраняем обновленный вайтлист
            await self.save_whitelist(whitelist)
            
            print(f"✅ Игрок {nickname} добавлен в вайтлист")
            return True
            
        except Exception as e:
            print(f"❌ Ошибка добавления игрока в вайтлист: {e}")
            return False
    
    async def remove_player(self, nickname: str) -> bool:
        """
        Удаление игрока из вайтлиста
        
        Args:
            nickname: Minecraft никнейм
        
        Returns:
            True если успешно удален, False если ошибка
        """
        try:
            whitelist = await self.load_whitelist()
            
            # Фильтруем список, убирая игрока
            original_length = len(whitelist)
            whitelist = [
                player for player in whitelist 
                if player.get('name', '').lower() != nickname.lower()
            ]
            
            if len(whitelist) == original_length:
                print(f"⚠️ Игрок {nickname} не найден в вайтлисте")
                return False
            
            # Сохраняем обновленный вайтлист
            await self.save_whitelist(whitelist)
            
            print(f"✅ Игрок {nickname} удален из вайтлиста")
            return True
            
        except Exception as e:
            print(f"❌ Ошибка удаления игрока из вайтлиста: {e}")
            return False
    
    async def get_whitelist_count(self) -> int:
        """
        Получение количества игроков в вайтлисте
        
        Returns:
            Количество игроков
        """
        whitelist = await self.load_whitelist()
        return len(whitelist)
    
    async def get_all_players(self) -> List[str]:
        """
        Получение списка всех игроков в вайтлисте
        
        Returns:
            Список никнеймов
        """
        whitelist = await self.load_whitelist()
        return [player.get('name', '') for player in whitelist]


# Тестирование менеджера вайтлиста
async def test_whitelist():
    """Тестовая функция для проверки работы менеджера"""
    manager = WhitelistManager("test_whitelist.json")
    
    print("Тестирование WhitelistManager\n")
    
    print("1. Добавление игрока Steve...")
    await manager.add_player("Steve")
    
    print("\n2. Проверка наличия игрока Steve...")
    is_whitelisted = await manager.is_in_whitelist("Steve")
    print(f"   Steve в вайтлисте: {is_whitelisted}")
    
    print("\n3. Получение списка игроков...")
    players = await manager.get_all_players()
    print(f"   Игроки: {players}")
    
    print("\n4. Получение количества игроков...")
    count = await manager.get_whitelist_count()
    print(f"   Количество: {count}")
    
    print("\n5. Получение UUID через Mojang API (для Notch)...")
    uuid = await manager.get_uuid_from_mojang("Notch")
    print(f"   UUID: {uuid}")
    
    print("\n✅ Тест завершен!")


if __name__ == '__main__':
    asyncio.run(test_whitelist())

