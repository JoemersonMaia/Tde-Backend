from models import db
from models.curso import Curso
from models.disciplina import Disciplina
from models.avaliacao import Avaliacao
from models.usuario import usuario_cursos
from utils.exceptions import ConflitoDados
from utils.validacao import objeto, texto, enumeracao, admin, obter, salvar
from utils.paginacao import paginar


class CursoService:
    @staticmethod
    def criar(dados, usuario):
        admin(usuario)
        objeto(dados)
        c = Curso(nome=texto(dados.get('nome'), 'nome'), descricao=texto(dados.get('descricao'), 'descricao', 5000),
                  formato=enumeracao(dados.get('formato'), 'formato', ('presencial', 'ead', 'semi-presencial')))
        db.session.add(c)
        salvar()
        return c

    @staticmethod
    def listar():
        return paginar(Curso.query.order_by(Curso.id), 'cursos')

    @staticmethod
    def atualizar(id_, dados, usuario):
        admin(usuario)
        objeto(dados)
        c = obter(Curso, id_)
        if 'nome' in dados:
            c.nome = texto(dados['nome'], 'nome')
        if 'descricao' in dados:
            c.descricao = texto(dados['descricao'], 'descricao', 5000)
        if 'formato' in dados:
            c.formato = enumeracao(dados['formato'], 'formato', ('presencial', 'ead', 'semi-presencial'))
        salvar()
        return c

    @staticmethod
    def remover(id_, usuario):
        admin(usuario)
        c = obter(Curso, id_)
        if (Disciplina.query.filter_by(curso_id=id_).first() or Avaliacao.query.filter_by(curso_id=id_).first()
            or db.session.execute(db.select(usuario_cursos.c.usuario_id).where(usuario_cursos.c.curso_id == id_).limit(1)).first()):
            raise ConflitoDados('Curso possui disciplinas, avaliações ou usuários associados')
        db.session.delete(c)
        salvar()
