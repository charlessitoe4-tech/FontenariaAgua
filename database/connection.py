
import sqlite3
from pathlib import Path


# Caminhos principais do projecto
BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "fontenaria.db"
SCHEMA_PATH = DATABASE_DIR / "schema.sql"


def get_connection():
    """
    Cria uma ligação à base de dados SQLite.
    """

    connection = sqlite3.connect(DATABASE_PATH)

    # Permite aceder aos resultados pelo nome das colunas
    connection.row_factory = sqlite3.Row

    # Activa a integridade das chaves estrangeiras
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():
    """
    Cria a base de dados e todas as tabelas
    caso ainda não existam.
    """

    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(
            f"Ficheiro de estrutura não encontrado: {SCHEMA_PATH}"
        )

    schema = SCHEMA_PATH.read_text(encoding="utf-8")

    connection = get_connection()

    try:
        connection.executescript(schema)
        connection.commit()

        print("Base de dados inicializada com sucesso!")

    except sqlite3.Error:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
