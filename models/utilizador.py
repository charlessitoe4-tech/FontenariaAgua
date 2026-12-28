
from database.connection import get_connection
from services.autenticacao import (
    gerar_hash_senha,
    verificar_senha,
    validar_senha
)


def cadastrar_utilizador(
    full_name,
    username,
    password,
    role="OPERATOR"
):
    full_name = full_name.strip()
    username = username.strip().lower()

    if not full_name:
        raise ValueError("O nome completo é obrigatório.")

    if not username:
        raise ValueError("O nome de utilizador é obrigatório.")

    if role not in ("ADMIN", "OPERATOR"):
        raise ValueError("Perfil de utilizador inválido.")

    validar_senha(password)
    senha_hash = gerar_hash_senha(password)

    connection = get_connection()

    try:
        existente = connection.execute(
            "SELECT id FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        if existente:
            raise ValueError(
                "Este nome de utilizador já está registado."
            )

        cursor = connection.execute(
            """
            INSERT INTO users (
                full_name,
                username,
                password_hash,
                role
            )
            VALUES (?, ?, ?, ?)
            """,
            (full_name, username, senha_hash, role)
        )

        connection.commit()
        return cursor.lastrowid

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def autenticar_utilizador(username, password):
    username = username.strip().lower()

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
            """,
            (username,)
        ).fetchone()

        if not utilizador or utilizador["is_active"] != 1:
            return None

        if not verificar_senha(
            password,
            utilizador["password_hash"]
        ):
            return None

        return {
            "id": utilizador["id"],
            "full_name": utilizador["full_name"],
            "username": utilizador["username"],
            "role": utilizador["role"]
        }

    finally:
        connection.close()


def alterar_senha_utilizador(
    utilizador_id,
    senha_actual,
    nova_senha
):
    if not senha_actual:
        raise ValueError(
            "Introduza a palavra-passe actual."
        )

    if not nova_senha:
        raise ValueError(
            "Introduza a nova palavra-passe."
        )

    if senha_actual == nova_senha:
        raise ValueError(
            "A nova palavra-passe deve ser diferente da actual."
        )

    validar_senha(nova_senha)

    connection = get_connection()

    try:
        utilizador = connection.execute(
            """
            SELECT password_hash, is_active
            FROM users
            WHERE id = ?
            """,
            (utilizador_id,)
        ).fetchone()

        if not utilizador:
            raise ValueError("Utilizador não encontrado.")

        if utilizador["is_active"] != 1:
            raise ValueError(
                "Esta conta encontra-se desactivada."
            )

        if not verificar_senha(
            senha_actual,
            utilizador["password_hash"]
        ):
            raise ValueError(
                "A palavra-passe actual está incorrecta."
            )

        novo_hash = gerar_hash_senha(nova_senha)

        connection.execute(
            """
            UPDATE users
            SET password_hash = ?
            WHERE id = ?
            """,
            (novo_hash, utilizador_id)
        )

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def listar_utilizadores():
    connection = get_connection()

    try:
        resultados = connection.execute(
            """
            SELECT
                id,
                full_name,
                username,
                role,
                is_active,
                created_at
            FROM users
            ORDER BY id DESC
            """
        ).fetchall()

        return [dict(utilizador) for utilizador in resultados]

    finally:
        connection.close()


def obter_utilizador(utilizador_id):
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
            (utilizador_id,)
        ).fetchone()

        return dict(utilizador) if utilizador else None

    finally:
        connection.close()


def atualizar_utilizador(
    utilizador_id,
    full_name,
    username,
    role,
    password=None
):
    full_name = full_name.strip()
    username = username.strip().lower()

    if not full_name:
        raise ValueError("O nome completo é obrigatório.")

    if not username:
        raise ValueError("O nome de utilizador é obrigatório.")

    if role not in ("ADMIN", "OPERATOR"):
        raise ValueError("Perfil de utilizador inválido.")

    connection = get_connection()

    try:
        utilizador = connection.execute(
            "SELECT id FROM users WHERE id = ?",
            (utilizador_id,)
        ).fetchone()

        if not utilizador:
            raise ValueError("Utilizador não encontrado.")

        existente = connection.execute(
            """
            SELECT id FROM users
            WHERE username = ? AND id != ?
            """,
            (username, utilizador_id)
        ).fetchone()

        if existente:
            raise ValueError(
                "Este nome de utilizador já está em utilização."
            )

        if password:
            validar_senha(password)
            senha_hash = gerar_hash_senha(password)

            connection.execute(
                """
                UPDATE users
                SET
                    full_name = ?,
                    username = ?,
                    role = ?,
                    password_hash = ?
                WHERE id = ?
                """,
                (
                    full_name,
                    username,
                    role,
                    senha_hash,
                    utilizador_id
                )
            )
        else:
            connection.execute(
                """
                UPDATE users
                SET
                    full_name = ?,
                    username = ?,
                    role = ?
                WHERE id = ?
                """,
                (
                    full_name,
                    username,
                    role,
                    utilizador_id
                )
            )

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def alterar_estado_utilizador(utilizador_id, estado):
    if estado not in (0, 1):
        raise ValueError("Estado de utilizador inválido.")

    connection = get_connection()

    try:
        utilizador = connection.execute(
            "SELECT id FROM users WHERE id = ?",
            (utilizador_id,)
        ).fetchone()

        if not utilizador:
            raise ValueError("Utilizador não encontrado.")

        connection.execute(
            """
            UPDATE users
            SET is_active = ?
            WHERE id = ?
            """,
            (estado, utilizador_id)
        )

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
