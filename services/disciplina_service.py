from models import db
from models.curso import Curso
from models.disciplina import Disciplina
from models.questao import Questao
from models.avaliacao import Avaliacao
from models.usuario import usuario_disciplinas
from utils.exceptions import ConflitoDados
from utils.validacao import objeto, texto, inteiro, enumeracao, admin, obter, salvar
from utils.paginacao import paginar


class DisciplinaService:
    @staticmethod
    def criar(dados, usuario):
        admin(usuario)
        objeto(dados)
        curso = obter(Curso, inteiro(dados.get('curso_id'), 'curso_id'))
        d = Disciplina(nome=texto(dados.get('nome'), 'nome'), descricao=texto(dados.get('descricao'), 'descricao', 5000),
                       carga_horaria=inteiro(dados.get('carga_horaria'), 'carga_horaria'),
                       turno=enumeracao(dados.get('turno'), 'turno', ('vespertino', 'noturno')), curso_id=curso.id)
        db.session.add(d)
        salvar()
        return d

    @staticmethod
    def listar(curso_id=None):
        q = Disciplina.query
        if curso_id is not None:
            obter(Curso, curso_id)
            q = q.filter_by(curso_id=curso_id)
        return paginar(q.order_by(Disciplina.id), 'disciplinas')

    @staticmethod
    def atualizar(id_, dados, usuario):
        admin(usuario)
        objeto(dados)
        d = obter(Disciplina, id_)
        if 'nome' in dados:
            d.nome = texto(dados['nome'], 'nome')
        if 'descricao' in dados:
            d.descricao = texto(dados['descricao'], 'descricao', 5000)
        if 'carga_horaria' in dados:
            d.carga_horaria = inteiro(dados['carga_horaria'], 'carga_horaria')
        if 'turno' in dados:
            d.turno = enumeracao(dados['turno'], 'turno', ('vespertino', 'noturno'))
        if 'curso_id' in dados:
            c = obter(Curso, inteiro(dados['curso_id'], 'curso_id'))
            if c.id != d.curso_id and Avaliacao.query.filter_by(disciplina_id=id_).first():
                raise ConflitoDados('Não é possível mudar o curso de disciplina com avaliações')
            d.curso_id = c.id
        salvar()
        return d

    @staticmethod
    def remover(id_, usuario):
        admin(usuario)
        d = obter(Disciplina, id_)
        if (Questao.query.filter_by(disciplina_id=id_).first() or Avaliacao.query.filter_by(disciplina_id=id_).first()
            or db.session.execute(db.select(usuario_disciplinas.c.usuario_id).where(usuario_disciplinas.c.disciplina_id == id_).limit(1)).first()):
            raise ConflitoDados('Disciplina possui questões, avaliações ou usuários associados')
        db.session.delete(d)
        salvar()
