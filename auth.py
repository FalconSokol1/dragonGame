import json
import hashlib
import os

USERS_FILE = os.path.join("data", "users.json")


def _load_users():
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2, ensure_ascii=False)


def _hash(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def register(username: str, password: str) -> tuple[bool, str]:
    if not username.strip() or not password.strip():
        return False, "Имя и пароль не могут быть пустыми"
    if len(username) < 3:
        return False, "Имя должно быть не менее 3 символов"
    if len(password) < 4:
        return False, "Пароль должен быть не менее 4 символов"
    users = _load_users()
    if username in users:
        return False, "Пользователь уже существует"
    users[username] = {
        "password": _hash(password),
        "settings": {
            "speed": "normal",
            "theme": "forest",
            "sound": True,
            "show_grid": True,
        },
    }
    _save_users(users)
    return True, "Регистрация успешна"


def login(username: str, password: str) -> tuple[bool, str]:
    users = _load_users()
    if username not in users:
        return False, "Пользователь не найден"
    if users[username]["password"] != _hash(password):
        return False, "Неверный пароль"
    return True, "Вход выполнен"


def get_settings(username: str) -> dict:
    users = _load_users()
    return users[username].get("settings", {})


def save_settings(username: str, settings: dict):
    users = _load_users()
    users[username]["settings"] = settings
    _save_users(users)
