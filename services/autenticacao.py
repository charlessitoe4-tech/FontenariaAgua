
import hashlib
import hmac
import secrets


ITERATIONS = 600_000
SALT_LENGTH = 32


def validar_senha(senha):
    """
    Verifica os requisitos mínimos de segurança.
    """

    if not isinstance(senha, str):
        raise ValueError("A palavra-passe é inválida.")

    if len(senha) < 8:
        raise ValueError(
            "A palavra-passe deve ter pelo menos 8 caracteres."
        )

    if not any(letra.isupper() for letra in senha):
        raise ValueError(
            "A palavra-passe deve conter pelo menos uma letra maiúscula."
        )

    if not any(letra.islower() for letra in senha):
        raise ValueError(
            "A palavra-passe deve conter pelo menos uma letra minúscula."
        )

    if not any(caracter.isdigit() for caracter in senha):
        raise ValueError(
            "A palavra-passe deve conter pelo menos um número."
        )

    return True


def gerar_hash_senha(senha):
    """
    Gera um hash seguro da palavra-passe usando PBKDF2.
    """

    validar_senha(senha)

    salt = secrets.token_bytes(SALT_LENGTH)

    hash_bytes = hashlib.pbkdf2_hmac(
        "sha256",
        senha.encode("utf-8"),
        salt,
        ITERATIONS
    )

    return (
        f"pbkdf2_sha256${ITERATIONS}$"
        f"{salt.hex()}${hash_bytes.hex()}"
    )


def verificar_senha(senha, senha_hash):
    """
    Verifica se a palavra-passe corresponde ao hash armazenado.
    """

    try:
        algoritmo, iteracoes, salt_hex, hash_original = (
            senha_hash.split("$")
        )

        if algoritmo != "pbkdf2_sha256":
            return False

        iteracoes = int(iteracoes)

        if iteracoes < 1:
            return False

        salt = bytes.fromhex(salt_hex)
        hash_armazenado = bytes.fromhex(hash_original)

        hash_calculado = hashlib.pbkdf2_hmac(
            "sha256",
            senha.encode("utf-8"),
            salt,
            iteracoes
        )

        return hmac.compare_digest(
            hash_calculado,
            hash_armazenado
        )

    except (AttributeError, ValueError, TypeError):
        return False
