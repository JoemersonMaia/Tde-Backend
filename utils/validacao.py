from datetime import date
from decimal import Decimal, InvalidOperation
import re
from models import db
from utils.exceptions import ErroValidacao, SemPermissao, UsuarioNaoEncontrado, ConflitoDados
from sqlalchemy.exc import IntegrityError


def objeto(dados):
    if not isinstance(dados, dict) or not dados:
        raise ErroValidacao('Informe um objeto JSON não vazio')
    return dados


def texto(valor, campo, maximo=120):
    if not isinstance(valor, str) or not valor.strip() or len(valor.strip()) > maximo:
        raise ErroValidacao(f'{campo}: informe texto não vazio de até {maximo} caracteres')
    return valor.strip()


def inteiro(valor, campo, minimo=1, maximo=2147483647):
    if type(valor) is not int or not minimo <= valor <= maximo:
        raise ErroValidacao(f'{campo}: informe inteiro entre {minimo} e {maximo}')
    return valor


def enumeracao(valor, campo, permitidos):
    if not isinstance(valor, str) or valor not in permitidos:
        raise ErroValidacao(f'{campo}: valores permitidos: {", ".join(permitidos)}')
    return valor


def email(valor):
    e = texto(valor, 'email').lower()
    if not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', e):
        raise ErroValidacao('Email inválido')
    return e


def senha(valor, campo='senha'):
    if not isinstance(valor, str) or not 6 <= len(valor) <= 256:
        raise ErroValidacao(f'{campo}: informe entre 6 e 256 caracteres')
    return valor


def data(valor, campo):
    if not isinstance(valor, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', valor):
        raise ErroValidacao(f'{campo}: use AAAA-MM-DD')
    try:
        return date.fromisoformat(valor)
    except ValueError:
        raise ErroValidacao(f'{campo}: data inválida')


def dinheiro(valor, campo):
    if type(valor) not in (int, float, str, Decimal):
        raise ErroValidacao(f'{campo}: valor inválido')
    try:
        d = Decimal(str(valor))
        if not d.is_finite() or not Decimal('0') < d <= Decimal('99999999.99') or d != d.quantize(Decimal('0.01')):
            raise InvalidOperation
        return d.quantize(Decimal('0.01'))
    except (InvalidOperation, ValueError):
        raise ErroValidacao(f'{campo}: informe valor positivo com até duas casas decimais')


def obter(model, id_):
    item = db.session.get(model, id_)
    if item is None:
        raise UsuarioNaoEncontrado(f'{model.__name__} não encontrado(a)')
    return item


def admin(usuario):
    if not usuario.is_admin:
        raise SemPermissao('Apenas administradores podem realizar esta operação')


def dono_ou_admin(usuario, autor_id):
    if not usuario.is_admin and usuario.id != autor_id:
        raise SemPermissao('Apenas o próprio autor ou administrador pode realizar esta operação')


def associado(usuario, disciplina_id):
    if not any(d.id == disciplina_id for d in usuario.disciplinas):
        raise SemPermissao('Usuário não associado à disciplina')


def autor_associado(usuario, disciplina_id):
    if usuario.tipo != 'autor':
        raise SemPermissao('Apenas usuários do tipo autor podem criar este recurso')
    associado(usuario, disciplina_id)


def ids_lista(valor, campo):
    if not isinstance(valor, list):
        raise ErroValidacao(f'{campo}: informe uma lista de IDs')
    ids = [inteiro(i, campo) for i in valor]
    if len(ids) != len(set(ids)):
        raise ErroValidacao(f'{campo}: IDs repetidos')
    return ids


def salvar():
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise ConflitoDados('Operação viola uma restrição de integridade do banco')
