
import sqlite3

from database.connection import get_connection
from services.validacoes import validar_dados_cliente

def cadastrar_cliente(dados):
    """
    Cadastra um cliente e gera o seu código automaticamente.
    """

    dados = validar_dados_cliente(dados)

    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        # Verifica possíveis cadastros duplicados
        duplicado = connection.execute(
            """
            SELECT id FROM clients
            WHERE LOWER(TRIM(full_name)) = LOWER(?)
              AND LOWER(TRIM(neighborhood)) = LOWER(?)
              AND LOWER(TRIM(house_number)) = LOWER(?)
              AND status != 'INACTIVE'
            LIMIT 1
            """,
            (
                dados["full_name"],
                dados["neighborhood"],
                dados["house_number"]
            )
        ).fetchone()

        if duplicado:
            raise ValueError(
                "Já existe um cliente com o mesmo nome e morada."
            )

        # Gera o próximo código dentro da transação
        resultado = connection.execute(
            """
            SELECT COALESCE(
                (SELECT seq FROM sqlite_sequence
                 WHERE name = 'clients'),
                0
            ) + 1 AS next_id
            """
        ).fetchone()

        client_code = f"CL-{resultado['next_id']:06d}"

        cursor = connection.execute(
            """
            INSERT INTO clients (
                client_code,
                full_name,
                phone,
                neighborhood,
                street,
                house_number,
                address_reference
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                client_code,
                dados["full_name"],
                dados["phone"],
                dados["neighborhood"],
                dados["street"],
                dados["house_number"],
                dados["address_reference"]
            )
        )

        client_id = cursor.lastrowid

        connection.commit()

        return {
            "id": client_id,
            "client_code": client_code,
            "message": "Cliente cadastrado com sucesso!"
        }

    except (ValueError, sqlite3.Error):
        connection.rollback()
        raise

    finally:
        connection.close()

def listar_clientes():
    """Devolve todos os clientes."""

    connection = get_connection()

    try:
        return connection.execute(
            """
            SELECT *
            FROM clients
            ORDER BY id DESC
            """
        ).fetchall()

    finally:
        connection.close()

def pesquisar_clientes(termo):
    """Pesquisa por código, nome, telefone ou número da casa."""

    termo = str(termo).strip()

    connection = get_connection()

    try:
        return connection.execute(
            """
            SELECT *
            FROM clients
            WHERE client_code LIKE ?
               OR full_name LIKE ?
               OR phone LIKE ?
               OR house_number LIKE ?
            ORDER BY full_name
            """,
            tuple([f"%{termo}%"] * 4)
        ).fetchall()

    finally:
        connection.close()

def obter_cliente(client_id):
    """Consulta um cliente pelo identificador interno."""

    connection = get_connection()

    try:
        return connection.execute(
            "SELECT * FROM clients WHERE id = ?",
            (client_id,)
        ).fetchone()

    finally:
        connection.close()

def atualizar_cliente(client_id, dados):
    """Actualiza os dados de um cliente sem alterar o seu código."""

    dados = validar_dados_cliente(dados)

    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        cliente = connection.execute(
            "SELECT id FROM clients WHERE id = ?",
            (client_id,)
        ).fetchone()

        if not cliente:
            raise ValueError("Cliente não encontrado.")

        duplicado = connection.execute(
            """
            SELECT id FROM clients
            WHERE LOWER(TRIM(full_name)) = LOWER(?)
              AND LOWER(TRIM(neighborhood)) = LOWER(?)
              AND LOWER(TRIM(house_number)) = LOWER(?)
              AND id != ?
              AND status != 'INACTIVE'
            LIMIT 1
            """,
            (
                dados["full_name"],
                dados["neighborhood"],
                dados["house_number"],
                client_id
            )
        ).fetchone()

        if duplicado:
            raise ValueError(
                "Já existe outro cliente com o mesmo nome e morada."
            )

        connection.execute(
            """
            UPDATE clients
            SET full_name = ?,
                phone = ?,
                neighborhood = ?,
                street = ?,
                house_number = ?,
                address_reference = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                dados["full_name"],
                dados["phone"],
                dados["neighborhood"],
                dados["street"],
                dados["house_number"],
                dados["address_reference"],
                client_id
            )
        )

        connection.commit()

        return "Dados do cliente actualizados com sucesso!"

    except (ValueError, sqlite3.Error):
        connection.rollback()
        raise

    finally:
        connection.close()

def alterar_estado_cliente(client_id, estado):
    """Desactiva ou reactiva um cliente sem apagar o histórico."""

    if estado not in ("ACTIVE", "INACTIVE", "SUSPENDED"):
        raise ValueError("Estado do cliente inválido.")

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            UPDATE clients
            SET status = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (estado, client_id)
        )

        if cursor.rowcount == 0:
            raise ValueError("Cliente não encontrado.")

        connection.commit()

        return "Estado do cliente actualizado com sucesso!"

    except (ValueError, sqlite3.Error):
        connection.rollback()
        raise

    finally:
        connection.close()