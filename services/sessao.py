
class Sessao:
    """
    Gere a sessão do utilizador autenticado.
    """

    _utilizador_actual = None

    @classmethod
    def iniciar(cls, utilizador):
        if not utilizador:
            raise ValueError("Não foi possível iniciar a sessão.")

        cls._utilizador_actual = dict(utilizador)

    @classmethod
    def terminar(cls):
        cls._utilizador_actual = None

    @classmethod
    def obter_utilizador(cls):
        if cls._utilizador_actual is None:
            return None

        return dict(cls._utilizador_actual)

    @classmethod
    def esta_activa(cls):
        return cls._utilizador_actual is not None

    @classmethod
    def e_administrador(cls):
        if not cls.esta_activa():
            return False

        return cls._utilizador_actual.get("role") == "ADMIN"

    @classmethod
    def e_operador(cls):
        if not cls.esta_activa():
            return False

        return cls._utilizador_actual.get("role") == "OPERATOR"

    @classmethod
    def exigir_sessao(cls):
        if not cls.esta_activa():
            raise PermissionError(
                "É necessário iniciar sessão para realizar esta operação."
            )

        return cls.obter_utilizador()

    @classmethod
    def exigir_administrador(cls):
        utilizador = cls.exigir_sessao()

        if utilizador["role"] != "ADMIN":
            raise PermissionError(
                "Não possui autorização para realizar esta operação."
            )

        return utilizador
