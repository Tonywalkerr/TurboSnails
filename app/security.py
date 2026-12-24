from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()  # выбирает Argon2id, потому что установлен argon2-cffi.

# Хэшируем пароль
def hash_password(password: str) -> str:
    return password_hash.hash(password)

# Функция валидации через метод верифи а не сравнением
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)
