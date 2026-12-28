
from getpass import getpass

from database.connection import get_connection
from services.autenticacao import (
    gerar_hash_senha,
    validar_senha
)


def listar_administradores():

    connection = get_connection()

    try:
        utilizadores = connection.execute(
            """
            SELECT
                id,
                full_name,
                username,
                role,
                is_active
            FROM users
            WHERE role = 'ADMIN'
            ORDER BY id
            """
        ).fetchall()

        return [dict(u) for u in utilizadores]

    finally:
        connection.close()


def recuperar_acesso():

    administradores = listar_administradores()

    if not administradores:
        print("\nNão existe nenhum administrador registado.")
        return

    print("\n======================================")
    print("       RECUPERAÇÃO DE ACESSO")
    print("       FONTENARIA ÁGUA")
    print("======================================")

    print("\nAdministradores encontrados:\n")

    for admin in administradores:

        estado = (
            "Activo"
            if admin["is_active"] == 1
            else "Desactivado"
        )

        print(f"ID: {admin['id']}")
        print(f"Nome: {admin['full_name']}")
        print(f"Utilizador: {admin['username']}")
        print(f"Perfil: Administrador")
        print(f"Estado: {estado}")
        print("--------------------------------------")

    try:
        utilizador_id = int(
            input("\nIntroduza o ID do administrador: ")
        )

    except ValueError:
        print("\nID inválido.")
        return

    administrador = next(
        (
            admin for admin in administradores
            if admin["id"] == utilizador_id
        ),
        None
    )

    if not administrador:
        print("\nAdministrador não encontrado.")
        return

    if administrador["is_active"] != 1:
        print("\nEsta conta está desactivada.")
        print("A recuperação foi cancelada.")
        return

    print(
        f"\nConta seleccionada: "
        f"{administrador['username']}"
    )

    nova_senha = getpass("\nNova palavra-passe: ")
    confirmar_senha = getpass("Confirmar palavra-passe: ")

    if nova_senha != confirmar_senha:
        print("\nAs palavras-passe não correspondem.")
        return

    try:
        validar_senha(nova_senha)

    except ValueError as erro:
        print(f"\nErro: {erro}")
        return

    senha_hash = gerar_hash_senha(nova_senha)

    connection = get_connection()

    try:
        connection.execute(
            """
            UPDATE users
            SET password_hash = ?
            WHERE id = ? AND role = 'ADMIN'
            """,
            (senha_hash, utilizador_id)
        )

        connection.commit()

        print("\n======================================")
        print("PALAVRA-PASSE ACTUALIZADA COM SUCESSO!")
        print("======================================")
        print(f"Utilizador: {administrador['username']}")
        print("Já pode entrar no sistema.")

    except Exception as erro:
        connection.rollback()
        print(f"\nErro ao actualizar: {erro}")

    finally:
        connection.close()


if __name__ == "__main__":
    recuperar_acesso()
