
from getpass import getpass

from database.connection import get_connection
from models.utilizador import cadastrar_utilizador


def administrador_existe():
    connection = get_connection()

    try:
        resultado = connection.execute(
            """
            SELECT id
            FROM users
            WHERE role = 'ADMIN'
            LIMIT 1
            """
        ).fetchone()

        return resultado is not None

    finally:
        connection.close()


def criar_primeiro_administrador():
    print("\n====================================")
    print("   CONFIGURAÇÃO DO FONTENARIA AGUA")
    print("       CRIAR ADMINISTRADOR")
    print("====================================\n")

    if administrador_existe():
        print("Já existe um administrador registado.")
        print("Não é necessário criar outra conta inicial.")
        return

    nome = input("Nome completo: ").strip()
    username = input("Nome de utilizador: ").strip()

    if not nome or not username:
        print("\nO nome e o utilizador são obrigatórios.")
        return

    senha = getpass("Palavra-passe: ")
    confirmar_senha = getpass("Confirmar palavra-passe: ")

    if senha != confirmar_senha:
        print("\nAs palavras-passe não correspondem.")
        return

    try:
        utilizador_id = cadastrar_utilizador(
            full_name=nome,
            username=username,
            password=senha,
            role="ADMIN"
        )

        print("\nAdministrador criado com sucesso!")
        print(f"Identificador: {utilizador_id}")
        print(f"Utilizador: {username}")
        print("Já podes iniciar sessão no sistema.")

    except ValueError as erro:
        print(f"\nErro: {erro}")

    except Exception as erro:
        print(f"\nNão foi possível criar o administrador: {erro}")


if __name__ == "__main__":
    criar_primeiro_administrador()
