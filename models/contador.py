
import sqlite3
import re

from datetime import date

from database.connection import get_connection


def validar_numero_contador(numero):
    """Valida a identificação do contador."""

    if not isinstance(numero, str):
        raise ValueError("O número do contador é inválido.")

    numero = numero.strip().upper()

    if not numero:
        raise ValueError("O número do contador é obrigatório.")

    if len(numero) > 50:
        raise ValueError("O número do contador é demasiado longo.")

    if not re.fullmatch(r"[A-Z0-9/-]+", numero):
        raise ValueError(
            "O número do contador contém caracteres inválidos."
        )

    return numero


def validar_data(data_texto):
    """Valida uma data no formato AAAA-MM-DD."""

    try:
        data_validada = date.fromisoformat(data_texto)
        return data_validada.isoformat()

    except (ValueError, TypeError):
        raise ValueError(
            "Data inválida. Utilize o formato AAAA-MM-DD."
        )


def cadastrar_contador(client_id, meter_number, installation_date):
    """Regista um contador para um cliente sem contador activo."""

    meter_number = validar_numero_contador(meter_number)
    installation_date = validar_data(installation_date)

    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        cliente = connection.execute(
            """
            SELECT id, full_name, status
            FROM clients
            WHERE id = ?
            """,
            (client_id,)
        ).fetchone()

        if not cliente:
            raise ValueError("Cliente não encontrado.")

        if cliente["status"] != "ACTIVE":
            raise ValueError(
                "Não é possível instalar um contador para "
                "um cliente inactivo ou suspenso."
            )

        contador_existente = connection.execute(
            """
            SELECT id
            FROM meters
            WHERE meter_number = ?
            """,
            (meter_number,)
        ).fetchone()

        if contador_existente:
            raise ValueError(
                "Este número de contador já está registado."
            )

        contador_activo = connection.execute(
            """
            SELECT id
            FROM meters
            WHERE client_id = ?
              AND status = 'ACTIVE'
            """,
            (client_id,)
        ).fetchone()

        if contador_activo:
            raise ValueError(
                "Este cliente já possui um contador activo. "
                "Utilize a opção de substituição."
            )

        cursor = connection.execute(
            """
            INSERT INTO meters (
                meter_number,
                client_id,
                installation_date,
                status
            )
            VALUES (?, ?, ?, 'ACTIVE')
            """,
            (
                meter_number,
                client_id,
                installation_date
            )
        )

        contador_id = cursor.lastrowid

        connection.commit()

        return {
            "id": contador_id,
            "meter_number": meter_number,
            "message": "Contador registado com sucesso!"
        }

    except (ValueError, sqlite3.Error):
        connection.rollback()
        raise

    finally:
        connection.close()


def listar_contadores():
    """Lista todos os contadores com os dados dos respectivos clientes."""

    connection = get_connection()

    try:
        return connection.execute(
            """
            SELECT
                m.id,
                m.meter_number,
                m.client_id,
                m.installation_date,
                m.removal_date,
                m.status,
                c.client_code,
                c.full_name,
                c.neighborhood,
                c.house_number
            FROM meters m
            INNER JOIN clients c
                ON c.id = m.client_id
            ORDER BY m.id DESC
            """
        ).fetchall()

    finally:
        connection.close()


def pesquisar_contadores(termo):
    """Pesquisa contadores por número, código ou nome do cliente."""

    termo = str(termo).strip()

    connection = get_connection()

    try:
        pesquisa = f"%{termo}%"

        return connection.execute(
            """
            SELECT
                m.id,
                m.meter_number,
                m.client_id,
                m.installation_date,
                m.removal_date,
                m.status,
                c.client_code,
                c.full_name,
                c.neighborhood,
                c.house_number
            FROM meters m
            INNER JOIN clients c
                ON c.id = m.client_id
            WHERE m.meter_number LIKE ?
               OR c.client_code LIKE ?
               OR c.full_name LIKE ?
               OR c.house_number LIKE ?
            ORDER BY m.id DESC
            """,
            (pesquisa, pesquisa, pesquisa, pesquisa)
        ).fetchall()

    finally:
        connection.close()


def obter_clientes_activos():
    """Devolve os clientes activos para associação a contadores."""

    connection = get_connection()

    try:
        return connection.execute(
            """
            SELECT id, client_code, full_name, neighborhood,
                   house_number
            FROM clients
            WHERE status = 'ACTIVE'
            ORDER BY full_name
            """
        ).fetchall()

    finally:
        connection.close()


def substituir_contador(
    contador_antigo_id,
    novo_numero,
    data_substituicao
):
    """
    Substitui um contador.
    O contador anterior fica no histórico e o novo fica activo.
    """

    novo_numero = validar_numero_contador(novo_numero)
    data_substituicao = validar_data(data_substituicao)

    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        antigo = connection.execute(
            """
            SELECT id, client_id, status, installation_date
            FROM meters
            WHERE id = ?
            """,
            (contador_antigo_id,)
        ).fetchone()

        if not antigo:
            raise ValueError("Contador anterior não encontrado.")

        if antigo["status"] != "ACTIVE":
            raise ValueError(
                "Só é possível substituir um contador activo."
            )

        if data_substituicao < antigo["installation_date"]:
            raise ValueError(
                "A data de substituição não pode ser anterior "
                "à data de instalação do contador."
            )

        cliente = connection.execute(
            """
            SELECT status
            FROM clients
            WHERE id = ?
            """,
            (antigo["client_id"],)
        ).fetchone()

        if not cliente or cliente["status"] != "ACTIVE":
            raise ValueError(
                "O cliente não está activo."
            )

        existente = connection.execute(
            """
            SELECT id
            FROM meters
            WHERE meter_number = ?
            """,
            (novo_numero,)
        ).fetchone()

        if existente:
            raise ValueError(
                "O novo número de contador já está registado."
            )

        connection.execute(
            """
            UPDATE meters
            SET status = 'REMOVED',
                removal_date = ?
            WHERE id = ?
            """,
            (
                data_substituicao,
                contador_antigo_id
            )
        )

        cursor = connection.execute(
            """
            INSERT INTO meters (
                meter_number,
                client_id,
                installation_date,
                status
            )
            VALUES (?, ?, ?, 'ACTIVE')
            """,
            (
                novo_numero,
                antigo["client_id"],
                data_substituicao
            )
        )

        novo_id = cursor.lastrowid

        connection.commit()

        return {
            "id": novo_id,
            "meter_number": novo_numero,
            "message": "Contador substituído com sucesso!"
        }

    except (ValueError, sqlite3.Error):
        connection.rollback()
        raise

    finally:
        connection.close()


def alterar_estado_contador(contador_id, novo_estado, data_operacao=None):
    """Altera o estado de um contador sem apagar o histórico."""

    estados_validos = ("ACTIVE", "REMOVED", "DAMAGED")

    if novo_estado not in estados_validos:
        raise ValueError("Estado do contador inválido.")

    if novo_estado == "ACTIVE":
        raise ValueError(
            "Para instalar ou reactivar um contador, "
            "utilize o procedimento de instalação."
        )

    data_operacao = validar_data(
        data_operacao or date.today().isoformat()
    )

    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        contador = connection.execute(
            """
            SELECT id, status, installation_date
            FROM meters
            WHERE id = ?
            """,
            (contador_id,)
        ).fetchone()

        if not contador:
            raise ValueError("Contador não encontrado.")

        if contador["status"] != "ACTIVE":
            raise ValueError(
                "Este contador já não está activo."
            )

        if data_operacao < contador["installation_date"]:
            raise ValueError(
                "A data da operação não pode ser anterior "
                "à instalação do contador."
            )

        connection.execute(
            """
            UPDATE meters
            SET status = ?,
                removal_date = ?
            WHERE id = ?
            """,
            (
                novo_estado,
                data_operacao,
                contador_id
            )
        )

        connection.commit()

        return "Estado do contador actualizado com sucesso!"

    except (ValueError, sqlite3.Error):
        connection.rollback()
        raise

    finally:
        connection.close()
