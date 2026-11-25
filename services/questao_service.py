from models import db
from models.questao import Questao
from models.disciplina import Disciplina
from models.avaliacao import AvaliacaoQuestao
from utils.exceptions import ErroValidacao, ConflitoDados
from utils.validacao import objeto, texto, inteiro, enumeracao, obter, associado, autor_associado, dono_ou_admin, salvar
from utils.paginacao import paginar


class QuestaoService:
    @staticmethod
    def _validar(dados):
        tipo = enumeracao(dados.get('tipo'), 'tipo', ('aberta', 'multipla_escolha'))
        dificuldade = enumeracao(dados.get('dificuldade'), 'dificuldade', ('facil', 'media', 'dificil'))
        descricao = texto(dados.get('descricao'), 'descricao', 10000)
        disciplina_id = obter(Disciplina, inteiro(dados.get('disciplina_id'), 'disciplina_id')).id
        if tipo == 'aberta':
            if dados.get('opcoes') not in (None, []) or dados.get('quantidade_opcoes') not in (None, 0) or dados.get('resposta_correta') is not None:
                raise ErroValidacao('Questão aberta não possui opções ou resposta correta de múltipla escolha')
            quantidade, opcoes, correta = 0, [], None
        else:
            quantidade = inteiro(dados.get('quantidade_opcoes'), 'quantidade_opcoes', 2, 26)
            opcoes = dados.get('opcoes')
            if not isinstance(opcoes, list) or len(opcoes) != quantidade:
                raise ErroValidacao('Quantidade de opções não confere')
            opcoes = [texto(o, 'opção', 3000) for o in opcoes]
            correta = inteiro(dados.get('resposta_correta'), 'resposta_correta', 1, quantidade)
        return dict(tipo=tipo, dificuldade=dificuldade, descricao=descricao, disciplina_id=disciplina_id,
                    quantidade_opcoes=quantidade, opcoes=opcoes, resposta_correta=correta)

    @classmethod
    def criar(cls, dados, usuario):
        objeto(dados)
        campos = cls._validar(dados)
        autor_associado(usuario, campos['disciplina_id'])
        q = Questao(**campos, autor_id=usuario.id)
        db.session.add(q)
        salvar()
        return q

    @staticmethod
    def listar(disciplina_id, usuario):
        obter(Disciplina, disciplina_id)
        associado(usuario, disciplina_id)  # Inclui admin: o enunciado exige vínculo para qualquer perfil.
        return paginar(Questao.query.filter_by(disciplina_id=disciplina_id).order_by(Questao.id), 'questoes')

    @classmethod
    def atualizar(cls, id_, dados, usuario):
        objeto(dados)
        q = obter(Questao, id_)
        dono_ou_admin(usuario, q.autor_id)
        campos = cls._validar(q.to_dict() | dados)
        if AvaliacaoQuestao.query.filter_by(questao_id=id_).first() and (campos['tipo'] != q.tipo or campos['disciplina_id'] != q.disciplina_id):
            raise ConflitoDados('Não altere tipo/disciplina de questão vinculada a uma avaliação')
        if campos['disciplina_id'] != q.disciplina_id and not usuario.is_admin:
            associado(usuario, campos['disciplina_id'])
        for campo, valor in campos.items():
            setattr(q, campo, valor)
        salvar()
        return q

    @staticmethod
    def remover(id_, usuario):
        q = obter(Questao, id_)
        dono_ou_admin(usuario, q.autor_id)
        if q.ja_utilizada or AvaliacaoQuestao.query.filter_by(questao_id=id_).first():
            raise ConflitoDados('Questão já utilizada em uma avaliação')
        db.session.delete(q)
        salvar()
