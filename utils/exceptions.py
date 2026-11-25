class ErroApi(Exception):
    status_code = 400

    def __init__(self, mensagem, status_code=None):
        super().__init__(mensagem)
        self.mensagem = mensagem
        if status_code is not None:
            self.status_code = status_code


class ErroValidacao(ErroApi):
    status_code = 400


class NaoAutenticado(ErroApi):
    status_code = 401


class SemPermissao(ErroApi):
    status_code = 403


class UsuarioNaoEncontrado(ErroApi):
    status_code = 404


class ConflitoDados(ErroApi):
    status_code = 409
