from models.usuario import Usuario
from utils.jwt_utils import gerar_token
from utils.exceptions import ErroValidacao, NaoAutenticado
from utils.validacao import objeto, texto


class AuthService:
    @staticmethod
    def login(dados):
        objeto(dados)
        email = texto(dados.get('email'), 'email').lower()
        senha = dados.get('senha')
        if not isinstance(senha, str) or not senha or len(senha) > 256:
            raise ErroValidacao('Informe email e senha válidos')
        usuario = Usuario.query.filter_by(email=email).first()
        if usuario is None or not usuario.verificar_senha(senha):
            raise NaoAutenticado('Email ou senha inválidos')
        return gerar_token(usuario)
