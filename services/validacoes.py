
import re

def validar_texto(valor, campo, minimo=2):
    """Valida campos de texto obrigatórios."""

    if not isinstance(valor, str):
        raise ValueError(f"{campo} deve ser um texto.")

    valor = valor.strip()

    if not valor:
        raise ValueError(f"O campo {campo} é obrigatório.")

    if len(valor) < minimo:
        raise ValueError(
            f"{campo} deve ter pelo menos {minimo} caracteres."
        )

    if len(valor) > 150:
        raise ValueError(f"{campo} não pode ultrapassar 150 caracteres.")

    return valor

def validar_nome(nome):
    nome = validar_texto(nome, "Nome completo", 3)

    if not any(letra.isalpha() for letra in nome):
        raise ValueError("Introduza um nome válido.")

    return nome

def validar_telefone(telefone):
    """Aceita telefone vazio ou números moçambicanos."""

    if telefone is None:
        return None

    telefone = telefone.strip()

    if not telefone:
        return None

    # Remove espaços, parênteses e hífen
    numero = re.sub(r"[\s()-]", "", telefone)

    if numero.startswith("+"):
        numero = numero[1:]

    if not numero.isdigit():
        raise ValueError("O telefone contém caracteres inválidos.")

    if len(numero) not in (9, 12):
        raise ValueError(
            "O telefone deve ter 9 dígitos ou 12 dígitos com código 258."
        )

    if len(numero) == 12 and not numero.startswith("258"):
        raise ValueError("O código internacional deve ser 258.")

    return numero

def validar_dados_cliente(dados):
    """Valida e normaliza todos os dados do cliente."""

    return {
        "full_name": validar_nome(dados.get("full_name")),
        "phone": validar_telefone(dados.get("phone")),
        "neighborhood": validar_texto(
            dados.get("neighborhood"), "Bairro"
        ),
        "street": (
            dados.get("street").strip()
            if dados.get("street") else None
        ),
        "house_number": validar_texto(
            dados.get("house_number"), "Número da casa", 1
        ),
        "address_reference": (
            dados.get("address_reference").strip()
            if dados.get("address_reference") else None
        )
    }