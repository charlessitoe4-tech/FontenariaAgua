
import hashlib
import hmac
import secrets

from database.connection import get_connection


# Algoritmo e número de iterações para proteger palavras-passe
ALGORITHM = "pbkdf2_sha256"
ITERATIONS = 600_000


def criar_hash_senha(senha):
    """
    Gera um hash seguro para uma palavra-passe.
    A palavra-passe original nunca é guardada na base de dados.
    """

    if not isinstance(senha, str) or len(senha) < 8:
        raise ValueError(
            "A palavra-passe deve ter pelo menos 8 caracteres."
        )

    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        senha.encode("utf-8"),
        salt,
        ITERATIONS
    )

    return (
        f"{ALGORITHM}$"
        f"{ITERATIONS}$"
        f"{salt.hex()}$"
        f"{password_hash.hex()}"
    )


def verificar_senha(senha, hash_guardado):
    """
    Compara uma palavra-passe com o hash armazenado.
    """

    try:
        if not isinstance(senha, str) or not isinstance(
            hash_guardado, str
        ):
            return False

        algorithm, iterations, salt_hex, stored_hash = (
            hash_guardado.split("$")
        )

        if algorithm != ALGORITHM:
            return False

        iterations = int(iterations)

        if iterations < 100_000 or iterations > 2_000_000:
            return False

        salt = bytes.fromhex(salt_hex)

        if len(salt) != 16:
            return False

        calculated_hash = hashlib.pbkdf2_hmac(
            "sha256",
            senha.encode("utf-8"),
            salt,
            iterations
        ).hex()

        return hmac.compare_digest(
            calculated_hash,
            stored_hash
        )

    except (ValueError, TypeError):
        return False


def autenticar_utilizador(username, senha):
    """
    Autentica um utilizador através do username e da palavra-passe.

    Devolve os dados do utilizador se as credenciais forem válidas.
    Devolve None se o acesso não for autorizado.
    """

    if not isinstance(username, str) or not isinstance(senha, str):
        return None

    username = username.strip()

    if not username or not senha:
        return None

    connection = get_connection()

    try:
        utilizador = connection.execute(
            """
            SELECT
                id,
                full_name,
                username,
                password_hash,
                role,
                is_active
            FROM users
            WHERE username = ?
            LIMIT 1
            """,
            (username,)
        ).fetchone()

        if utilizador is None:
            return None

        if utilizador["is_active"] != 1:
            return None

        if not verificar_senha(
            senha,
            utilizador["password_hash"]
        ):
            return None

        return {
            "id": utilizador["id"],
            "full_name": utilizador["full_name"],
            "username": utilizador["username"],
            "role": utilizador["role"],
            "is_active": utilizador["is_active"]
        }

    finally:
        connection.close()


def obter_utilizador_por_id(user_id):
    """
    Obtém os dados de um utilizador através do seu ID.
    """

    connection = get_connection()

    try:
        utilizador = connection.execute(
            """
            SELECT
                id,
                full_name,
                username,
                role,
                is_active,
                created_at
            FROM users
            WHERE id = ?
            """,
            (user_id,)
        ).fetchone()

        if utilizador is None:
            return None

        return dict(utilizador)

    finally:
        connection.close()
