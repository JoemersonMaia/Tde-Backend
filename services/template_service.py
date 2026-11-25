import re
from models import db
from models.template import Template
from utils.exceptions import ErroValidacao
from utils.validacao import objeto, texto, inteiro, admin, obter, salvar
from utils.paginacao import paginar


class TemplateService:
    @staticmethod
    def validar_config(config):
        objeto(config)
        if set(config) - {'instituicao', 'titulo', 'rodape', 'cor', 'tamanho_fonte', 'linhas_abertas'}:
            raise ErroValidacao('Configuração contém campos não reconhecidos')
        cor = config.get('cor', '#222222')
        if not isinstance(cor, str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', cor):
            raise ErroValidacao('cor: informe uma cor hexadecimal #RRGGBB')
        return {'instituicao': texto(config.get('instituicao'), 'instituicao', 160),
                'titulo': texto(config.get('titulo'), 'titulo', 100),
                'rodape': texto(config.get('rodape', 'Boa prova!'), 'rodape', 160),
                'cor': cor, 'tamanho_fonte': inteiro(config.get('tamanho_fonte', 11), 'tamanho_fonte', 9, 14),
                'linhas_abertas': inteiro(config.get('linhas_abertas', 4), 'linhas_abertas', 1, 15)}

    @classmethod
    def _campos(cls, dados):
        arquivo = texto(dados.get('nome_arquivo'), 'nome_arquivo')
        if not re.fullmatch(r'[a-zA-Z0-9_-]+\.json', arquivo):
            raise ErroValidacao('nome_arquivo deve ser um nome simples terminado em .json')
        return dict(nome=texto(dados.get('nome'), 'nome'), nome_arquivo=arquivo,
                    configuracao=cls.validar_config(dados.get('configuracao')))

    @classmethod
    def criar(cls, dados, usuario):
        admin(usuario)
        objeto(dados)
        t = Template(**cls._campos(dados))
        db.session.add(t)
        salvar()
        return t

    @staticmethod
    def listar():
        return paginar(Template.query.order_by(Template.id), 'templates')

    @classmethod
    def atualizar(cls, id_, dados, usuario):
        admin(usuario)
        objeto(dados)
        t = obter(Template, id_)
        campos = cls._campos(t.to_dict() | dados)
        for k, v in campos.items():
            setattr(t, k, v)
        salvar()
        return t

    @staticmethod
    def remover(id_, usuario):
        admin(usuario)
        t = obter(Template, id_)
        db.session.delete(t)
        salvar()
