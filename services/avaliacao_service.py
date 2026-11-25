from datetime import date
from decimal import Decimal
from models import db
from models.avaliacao import Avaliacao, AvaliacaoQuestao, TIPOS_AVALIACAO
from models.usuario import Usuario
from models.curso import Curso
from models.disciplina import Disciplina
from models.questao import Questao
from utils.exceptions import ErroValidacao, SemPermissao
from utils.validacao import objeto, texto, inteiro, dinheiro, enumeracao, data, obter, autor_associado, associado, dono_ou_admin, salvar
from utils.paginacao import paginar


class AvaliacaoService:
    @staticmethod
    def _campos(dados):
        curso = obter(Curso, inteiro(dados.get('curso_id'), 'curso_id'))
        disc = obter(Disciplina, inteiro(dados.get('disciplina_id'), 'disciplina_id'))
        if disc.curso_id != curso.id:
            raise ErroValidacao('Disciplina não pertence ao curso informado')
        return dict(curso_id=curso.id, disciplina_id=disc.id,
                    semestre=texto(dados.get('semestre'), 'semestre', 30),
                    docente=texto(dados.get('docente'), 'docente'),
                    data_avaliacao=data(dados.get('data_avaliacao'), 'data_avaliacao'),
                    data_elaboracao=data(dados.get('data_elaboracao', date.today().isoformat()), 'data_elaboracao'),
                    tipo=enumeracao(dados.get('tipo'), 'tipo', TIPOS_AVALIACAO),
                    valor=dinheiro(dados.get('valor'), 'valor'),
                    quantidade_multipla_escolha=inteiro(dados.get('quantidade_multipla_escolha'), 'quantidade_multipla_escolha', 0, 500),
                    quantidade_abertas=inteiro(dados.get('quantidade_abertas'), 'quantidade_abertas', 0, 500))

    @staticmethod
    def _questoes(lista, campos):
        if not isinstance(lista, list):
            raise ErroValidacao('Informe questoes como lista de objetos com questao_id e valor')
        if len(lista) != campos['quantidade_multipla_escolha'] + campos['quantidade_abertas']:
            raise ErroValidacao('Número de questões não corresponde às quantidades da avaliação')
        if not lista:
            raise ErroValidacao('Uma avaliação deve conter pelo menos uma questão')
        vistos, itens = set(), []
        contagem = {'aberta': 0, 'multipla_escolha': 0}
        soma = Decimal('0')
        for ordem, dado in enumerate(lista, 1):
            objeto(dado)
            qid = inteiro(dado.get('questao_id'), 'questao_id')
            if qid in vistos:
                raise ErroValidacao('Questão repetida na avaliação')
            vistos.add(qid)
            q = obter(Questao, qid)
            if q.disciplina_id != campos['disciplina_id']:
                raise ErroValidacao('Todas as questões devem pertencer à disciplina da avaliação')
            v = dinheiro(dado.get('valor'), 'valor da questão')
            contagem[q.tipo] += 1
            soma += v
            itens.append((q, v, ordem))
        if contagem['aberta'] != campos['quantidade_abertas'] or contagem['multipla_escolha'] != campos['quantidade_multipla_escolha']:
            raise ErroValidacao('Quantidade por tipo de questão não confere')
        if soma != campos['valor']:
            raise ErroValidacao('A soma dos valores das questões deve ser igual ao valor da avaliação')
        return itens

    @staticmethod
    def _aplicar_itens(a, itens):
        # Reutiliza a linha da associação quando a questão continua na prova;
        # evita conflitos com a chave primária composta em atualizações.
        antigos = {i.questao_id: i for i in a.itens}
        novos = []
        for q, v, ordem in itens:
            item = antigos.get(q.id)
            if item is None:
                item = AvaliacaoQuestao(questao_id=q.id)
            item.valor, item.ordem = v, ordem
            q.ja_utilizada = True
            novos.append(item)
        a.itens = novos

    @classmethod
    def criar(cls, dados, usuario):
        objeto(dados)
        campos = cls._campos(dados)
        autor_associado(usuario, campos['disciplina_id'])
        itens = cls._questoes(dados.get('questoes'), campos)
        a = Avaliacao(**campos, autor_id=usuario.id)
        cls._aplicar_itens(a, itens)
        db.session.add(a)
        salvar()
        return a

    @classmethod
    def atualizar(cls, id_, dados, usuario):
        objeto(dados)
        a = obter(Avaliacao, id_)
        dono_ou_admin(usuario, a.autor_id)
        # Autor da avaliação não pode ser trocado por simples envio de um ID.
        if 'autor_id' in dados:
            raise ErroValidacao('O autor da avaliação é imutável')
        completo = a.to_dict() | dados
        campos = cls._campos(completo)
        if campos['disciplina_id'] != a.disciplina_id:
            associado(obter(Usuario, a.autor_id), campos['disciplina_id'])
        itens = cls._questoes(completo.get('questoes'), campos)
        for k, v in campos.items():
            setattr(a, k, v)
        cls._aplicar_itens(a, itens)
        salvar()
        return a

    @classmethod
    def associar_questoes(cls, id_, dados, usuario):
        objeto(dados)
        if 'questoes' not in dados:
            raise ErroValidacao('Informe a lista questoes')
        if set(dados) - {'questoes', 'quantidade_abertas', 'quantidade_multipla_escolha', 'valor'}:
            raise ErroValidacao('Informe apenas questões, quantidades e valor')
        return cls.atualizar(id_, dados, usuario)

    @staticmethod
    def listar(usuario, disciplina_id=None, autor_id=None):
        q = Avaliacao.query
        if not usuario.is_admin:
            if autor_id is None or autor_id != usuario.id:
                raise SemPermissao('Listagens gerais são de admin; autores devem informar o próprio autor_id')
            autor_id = usuario.id
        if disciplina_id is not None:
            obter(Disciplina, disciplina_id)
            q = q.filter_by(disciplina_id=disciplina_id)
        if autor_id is not None:
            obter(Usuario, autor_id)
            q = q.filter_by(autor_id=autor_id)
        return paginar(q.order_by(Avaliacao.id), 'avaliacoes', lambda a: a.to_dict(incluir_questoes=False))

    @staticmethod
    def remover(id_, usuario):
        a = obter(Avaliacao, id_)
        dono_ou_admin(usuario, a.autor_id)
        db.session.delete(a)
        salvar()
