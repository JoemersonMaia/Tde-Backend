from functools import wraps
from datetime import datetime, timezone
import jwt
from flask import request, current_app
from models import db
from models.usuario import Usuario
from utils.exceptions import NaoAutenticado


def gerar_token(usuario):
    agora = datetime.now(timezone.utc)
    payload = {'usuario_id': usuario.id, 'tipo': usuario.tipo, 'iat': agora,
               'exp': agora + current_app.config['JWT_EXPIRATION_DELTA']}
    return jwt.encode(payload, current_app.config['JWT_SECRET_KEY'], algorithm=current_app.config['JWT_ALGORITHM'])


def decodificar_token(token):
    try:
        return jwt.decode(token, current_app.config['JWT_SECRET_KEY'],
                          algorithms=[current_app.config['JWT_ALGORITHM']],
                          options={'require': ['exp', 'iat', 'usuario_id']})
    except jwt.ExpiredSignatureError:
        raise NaoAutenticado('Token expirado')
    except jwt.InvalidTokenError:
        raise NaoAutenticado('Token inválido')


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        partes = request.headers.get('Authorization', '').split()
        if len(partes) != 2 or partes[0] != 'Bearer':
            raise NaoAutenticado('Token ausente ou inválido. Utilize Bearer <token>')
        payload = decodificar_token(partes[1])
        if type(payload['usuario_id']) is not int:
            raise NaoAutenticado('Token inválido')
        usuario = db.session.get(Usuario, payload['usuario_id'])
        if usuario is None:
            raise NaoAutenticado('Usuário do token não encontrado')
        request.usuario_atual = usuario
        return f(*args, **kwargs)
    return decorated
