from flask import current_app
from models import db
from models.usuario import Usuario, TipoUsuario
from models.curso import Curso
from models.disciplina import Disciplina
from models.questao import Questao
from models.avaliacao import Avaliacao
from utils.exceptions import ErroValidacao, SemPermissao, NaoAutenticado, ConflitoDados, ErroApi
from utils.validacao import objeto, texto, email, senha, enumeracao, admin, obter, ids_lista, salvar
from utils.paginacao import paginar


class UsuarioService:
    @staticmethod
    def criar_usuario(dados, usuario_solicitante):
        admin(usuario_solicitante)
        objeto(dados)
        e = email(dados.get('email'))
        if Usuario.query.filter_by(email=e).first():
            raise ConflitoDados('Já existe um usuário cadastrado com este email')
        u = Usuario(email=e, nome=texto(dados.get('nome'), 'nome'),
                    tipo=enumeracao(dados.get('tipo'), 'tipo', TipoUsuario.VALORES))
        u.definir_senha(senha(dados.get('senha')))
        db.session.add(u)
        salvar()
        return u

    @staticmethod
    def listar_usuarios(usuario_solicitante):
        admin(usuario_solicitante)
        return paginar(Usuario.query.order_by(Usuario.id), 'usuarios')

    @staticmethod
    def buscar_usuario_por_id(usuario_id):
        return obter(Usuario, usuario_id)

    @staticmethod
    def atualizar_usuario(usuario_id, dados, usuario_solicitante):
        if usuario_solicitante.id != usuario_id:
            raise SemPermissao('Você só pode alterar as suas próprias informações')
        objeto(dados)
        if set(dados) - {'nome', 'email', 'senha_atual', 'senha_nova'}:
            raise ErroValidacao('Somente nome, email e senha podem ser alterados pelo usuário')
        u = obter(Usuario, usuario_id)
        if 'nome' in dados:
            u.nome = texto(dados['nome'], 'nome')
        if 'email' in dados:
            e = email(dados['email'])
            if Usuario.query.filter(Usuario.email == e, Usuario.id != usuario_id).first():
                raise ConflitoDados('Já existe um usuário cadastrado com este email')
            u.email = e
        if 'senha_atual' in dados or 'senha_nova' in dados:
            atual, nova = dados.get('senha_atual'), dados.get('senha_nova')
            if not isinstance(atual, str) or not atual or nova is None:
                raise ErroValidacao('Informe senha_atual e senha_nova')
            if not u.verificar_senha(atual):
                raise NaoAutenticado('Senha atual incorreta')
            u.definir_senha(senha(nova, 'senha_nova'))
        salvar()
        return u

    @staticmethod
    def remover_usuario(usuario_id, usuario_solicitante):
        admin(usuario_solicitante)
        u = obter(Usuario, usuario_id)
        if u.id == usuario_solicitante.id:
            raise SemPermissao('Administrador não pode remover a própria conta')
        if Questao.query.filter_by(autor_id=u.id).first() or Avaliacao.query.filter_by(autor_id=u.id).first():
            raise ConflitoDados('Usuário possui questões ou avaliações de sua autoria')
        db.session.delete(u)
        salvar()

    @staticmethod
    def resetar_senha(usuario_id, solicitante):
        admin(solicitante)
        if usuario_id == solicitante.id:
            raise SemPermissao('Use a redefinição da própria senha')
        u = obter(Usuario, usuario_id)
        padrao = current_app.config.get('SENHA_PADRAO_RESET')
        if not isinstance(padrao, str) or not 6 <= len(padrao) <= 256:
            raise ErroApi('Senha padrão não configurada no ambiente', 500)
        u.definir_senha(padrao)
        salvar()

    @staticmethod
    def associar_cursos(usuario_id, dados, solicitante):
        admin(solicitante)
        objeto(dados)
        u = obter(Usuario, usuario_id)
        u.cursos = [obter(Curso, i) for i in ids_lista(dados.get('curso_ids'), 'curso_ids')]
        salvar()
        return u

    @staticmethod
    def associar_disciplinas(usuario_id, dados, solicitante):
        admin(solicitante)
        objeto(dados)
        u = obter(Usuario, usuario_id)
        u.disciplinas = [obter(Disciplina, i) for i in ids_lista(dados.get('disciplina_ids'), 'disciplina_ids')]
        salvar()
        return u
