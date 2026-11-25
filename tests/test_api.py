"""Testes HTTP independentes usando SQLite em memória."""
from base64 import b64decode
from datetime import timedelta, datetime, timezone
import jwt
import pytest
from app import create_app
from config import Config
from models import db
from models.usuario import Usuario


class TestConfig(Config):
    TESTING = True
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    JWT_SECRET_KEY = 'segredo-exclusivo-para-testes-com-mais-de-32-caracteres'
    SENHA_PADRAO_RESET = 'Padrao123!'
    JWT_EXPIRATION_DELTA = timedelta(minutes=60)


@pytest.fixture
def app():
    a = create_app(TestConfig)
    with a.app_context():
        for email, nome, tipo, senha in [('admin@email.com','Administrador','admin','admin123'),('joao@email.com','João','autor','autor123'),('maria@email.com','Maria','autor','autor456')]:
            u = Usuario(email=email, nome=nome, tipo=tipo)
            u.definir_senha(senha)
            db.session.add(u)
        db.session.commit()
    return a


@pytest.fixture
def client(app):
    return app.test_client()


def login(client, email='admin@email.com', senha='admin123'):
    r = client.post('/login', json={'email':email,'senha':senha})
    assert r.status_code == 200, r.get_json()
    return {'Authorization':'Bearer '+r.get_json()['token']}


def chamar(client, metodo, url, headers=None, json=None, status=200):
    r = client.open(url, method=metodo, headers=headers, json=json)
    assert r.status_code == status, (metodo, url, r.status_code, r.get_json())
    return r.get_json()


CURSO = dict(nome='ADS', descricao='Curso de tecnologia', formato='presencial')
DISC = dict(nome='Backend', descricao='API REST', carga_horaria=80, turno='noturno', curso_id=1)
ABERTA = dict(tipo='aberta', dificuldade='media', descricao='Explique o MVC.', disciplina_id=1)
MULTIPLA = dict(tipo='multipla_escolha', dificuldade='facil', descricao='Qual método cria um recurso?', disciplina_id=1, quantidade_opcoes=3, opcoes=['GET','POST','DELETE'], resposta_correta=2)
AVALIACAO = dict(curso_id=1,disciplina_id=1,semestre='2026.2',docente='João',data_avaliacao='2026-12-01',tipo='AV2',valor=10,quantidade_multipla_escolha=1,quantidade_abertas=1,questoes=[{'questao_id':1,'valor':4},{'questao_id':2,'valor':6}])
TEMPLATE = dict(nome='Clássico',nome_arquivo='classico.json',configuracao=dict(instituicao='UNIFAN',titulo='Avaliação',cor='#123456',rodape='Boa prova!',tamanho_fonte=11,linhas_abertas=4))


@pytest.fixture
def cenario(client):
    admin=login(client)
    autor=login(client,'joao@email.com','autor123')
    outro=login(client,'maria@email.com','autor456')
    chamar(client,'POST','/cursos',admin,CURSO,201)
    chamar(client,'POST','/disciplinas',admin,DISC,201)
    chamar(client,'PUT','/usuarios/2/cursos',admin,{'curso_ids':[1]})
    chamar(client,'PUT','/usuarios/2/disciplinas',admin,{'disciplina_ids':[1]})
    return admin,autor,outro


@pytest.fixture
def questoes(client, cenario):
    admin,autor,outro=cenario
    chamar(client,'POST','/questoes',autor,ABERTA,201)
    chamar(client,'POST','/questoes',autor,MULTIPLA,201)
    return cenario


@pytest.fixture
def prova(client, questoes):
    admin,autor,outro=questoes
    chamar(client,'POST','/avaliacoes',autor,AVALIACAO,201)
    return questoes


def test_login_valido(client):
    assert login(client)['Authorization'].startswith('Bearer ')


@pytest.mark.parametrize('corpo,status',[({'email':'admin@email.com','senha':'errada'},401),({'email':'naoexiste@email.com','senha':'x'},401),({'email':'admin@email.com'},400),([1],400),({'email':1,'senha':'x'},400)])
def test_login_invalido(client,corpo,status):
    chamar(client,'POST','/login',json=corpo,status=status)


@pytest.mark.parametrize('url',['/','/usuarios','/cursos','/disciplinas','/disciplinas/1/questoes','/avaliacoes','/templates'])
def test_rotas_protegidas(client,url):
    chamar(client,'GET',url,status=401)


def test_jwt_expirado(client):
    agora=datetime.now(timezone.utc)
    t=jwt.encode({'usuario_id':1,'iat':agora-timedelta(hours=2),'exp':agora-timedelta(hours=1)},TestConfig.JWT_SECRET_KEY,algorithm='HS256')
    chamar(client,'GET','/usuarios',{'Authorization':'Bearer '+t},status=401)
    chamar(client,'GET','/usuarios',{'Authorization':'Bearer invalido'},status=401)


def test_usuario_crud_e_paginacao(client):
    admin=login(client)
    autor=login(client,'joao@email.com','autor123')
    dados=dict(email='novo@email.com',nome='Novo',tipo='autor',senha='abcdef')
    u=chamar(client,'POST','/usuarios',admin,dados,201)['usuario']
    assert 'senha' not in u and 'senha_hash' not in u
    chamar(client,'POST','/usuarios',admin,dados,409)
    chamar(client,'POST','/usuarios',autor,dados,403)
    p=chamar(client,'GET','/usuarios?pagina=2&limite=1',admin)
    assert p['total']==4 and len(p['usuarios'])==1 and p['usuarios'][0]['id']==2
    chamar(client,'GET','/usuarios?limite=0',admin,status=400)
    chamar(client,'GET','/usuarios',autor,status=403)
    chamar(client,'PUT','/usuarios/2',autor,{'nome':'Novo nome'})
    chamar(client,'PUT','/usuarios/1',autor,{'nome':'X'},403)
    chamar(client,'PUT','/usuarios/2',autor,{'tipo':'admin'},400)
    chamar(client,'DELETE','/usuarios/4',autor,status=403)
    chamar(client,'DELETE','/usuarios/4',admin)
    chamar(client,'DELETE','/usuarios/999',admin,status=404)


def test_redefinicao_e_reset(client):
    admin=login(client)
    autor=login(client,'joao@email.com','autor123')
    chamar(client,'PUT','/usuarios/2',autor,{'senha_nova':'senha123'},400)
    chamar(client,'PUT','/usuarios/2',autor,{'senha_atual':'errada','senha_nova':'senha123'},401)
    chamar(client,'PUT','/usuarios/2',autor,{'senha_atual':'autor123','senha_nova':'senha123'})
    chamar(client,'POST','/login',json={'email':'joao@email.com','senha':'autor123'},status=401)
    login(client,'joao@email.com','senha123')
    chamar(client,'POST','/usuarios/2/reset-senha',autor,status=403)
    chamar(client,'POST','/usuarios/2/reset-senha',admin)
    login(client,'joao@email.com','Padrao123!')


def test_cursos_disciplinas_crud(client,cenario):
    admin,autor,outro=cenario
    chamar(client,'POST','/cursos',autor,CURSO,403)
    c2=chamar(client,'POST','/cursos',admin,CURSO|{'nome':'Engenharia'},201)['curso']
    chamar(client,'PUT',f'/cursos/{c2["id"]}',admin,{'formato':'ead'})
    chamar(client,'PUT','/cursos/1',autor,{'nome':'X'},403)
    assert chamar(client,'GET','/cursos?limite=1',autor)['total']==2
    chamar(client,'DELETE','/cursos/1',admin,status=409)
    chamar(client,'DELETE',f'/cursos/{c2["id"]}',admin)
    chamar(client,'POST','/disciplinas',autor,DISC,403)
    d2=chamar(client,'POST','/disciplinas',admin,DISC|{'nome':'Banco'},201)['disciplina']
    chamar(client,'PUT',f'/disciplinas/{d2["id"]}',admin,{'turno':'vespertino'})
    chamar(client,'PUT','/disciplinas/1',autor,{'nome':'X'},403)
    assert chamar(client,'GET','/disciplinas?limite=1',outro)['total']==2
    assert chamar(client,'GET','/cursos/1/disciplinas',autor)['total']==2
    chamar(client,'DELETE','/disciplinas/1',admin,status=409)
    chamar(client,'DELETE',f'/disciplinas/{d2["id"]}',admin)
    chamar(client,'PUT','/usuarios/3/cursos',autor,{'curso_ids':[1]},403)
    chamar(client,'PUT','/usuarios/3/disciplinas',admin,{'disciplina_ids':[999]},404)


def test_questoes_permissoes_e_validacao(client,questoes):
    admin,autor,outro=questoes
    chamar(client,'POST','/questoes',admin,ABERTA,403)
    chamar(client,'POST','/questoes',outro,ABERTA,403)
    chamar(client,'POST','/questoes',autor,MULTIPLA|{'resposta_correta':4},400)
    assert chamar(client,'GET','/disciplinas/1/questoes?limite=1',autor)['total']==2
    chamar(client,'GET','/disciplinas/1/questoes',outro,status=403)
    chamar(client,'PUT','/questoes/1',outro,{'descricao':'X'},403)
    chamar(client,'PUT','/questoes/1',admin,{'descricao':'Explique a arquitetura MVC.'})
    chamar(client,'PUT','/questoes/2',autor,{'dificuldade':'dificil'})
    chamar(client,'DELETE','/questoes/1',outro,status=403)
    chamar(client,'DELETE','/questoes/1',autor)
    chamar(client,'DELETE','/questoes/2',admin)


def test_avaliacoes_validacao(client,questoes):
    admin,autor,outro=questoes
    chamar(client,'POST','/avaliacoes',admin,AVALIACAO,403)
    chamar(client,'POST','/avaliacoes',outro,AVALIACAO,403)
    chamar(client,'POST','/avaliacoes',autor,AVALIACAO|{'quantidade_abertas':2},400)
    chamar(client,'POST','/avaliacoes',autor,AVALIACAO|{'valor':11},400)
    chamar(client,'POST','/avaliacoes',autor,AVALIACAO|{'tipo':'INVALIDA'},400)
    chamar(client,'POST','/avaliacoes',autor,AVALIACAO|{'questoes':[{'questao_id':1,'valor':5},{'questao_id':1,'valor':5}]},400)
    chamar(client,'POST','/avaliacoes',autor,AVALIACAO,201)


def test_avaliacoes_listagens_atualizacao_remocao(client,prova):
    admin,autor,outro=prova
    for url in ('/avaliacoes','/avaliacoes/disciplina/1','/avaliacoes/autor/2','/avaliacoes/disciplina/1/autor/2','/avaliacoes?disciplina_id=1&autor_id=2&limite=1'):
        assert chamar(client,'GET',url,admin)['total']==1
        if '/autor/2' in url or 'autor_id=2' in url:
            assert chamar(client,'GET',url,autor)['total']==1
        else:
            chamar(client,'GET',url,autor,status=403)
    assert chamar(client,'GET','/avaliacoes/autor/3',outro)['total']==0
    chamar(client,'GET','/avaliacoes/autor/2',outro,status=403)
    chamar(client,'PUT','/avaliacoes/1',outro,{'docente':'X'},403)
    chamar(client,'PUT','/avaliacoes/1',admin,{'tipo':'AV2-ADAPTADA'})
    chamar(client,'PUT','/avaliacoes/1',autor,{'semestre':'2027.1'})
    novos=[{'questao_id':2,'valor':7},{'questao_id':1,'valor':3}]
    a=chamar(client,'PUT','/avaliacoes/1/questoes',autor,{'questoes':novos})['avaliacao']
    assert a['questoes'][0]['questao_id']==2 and a['questoes'][0]['valor']==7
    chamar(client,'DELETE','/questoes/1',admin,status=409)
    chamar(client,'DELETE','/usuarios/2',admin,status=409)
    chamar(client,'DELETE','/avaliacoes/1',outro,status=403)
    chamar(client,'DELETE','/avaliacoes/1',autor)
    assert chamar(client,'GET','/avaliacoes',admin)['total']==0
    chamar(client,'DELETE','/questoes/1',admin,status=409)


def test_templates_e_pdf(client,prova):
    admin,autor,outro=prova
    chamar(client,'POST','/templates',autor,TEMPLATE,403)
    chamar(client,'POST','/templates',admin,TEMPLATE,201)
    chamar(client,'POST','/templates',admin,TEMPLATE|{'nome_arquivo':'../x.json'},400)
    assert chamar(client,'GET','/templates',autor)['total']==1
    chamar(client,'PUT','/templates/1',autor,{'nome':'X'},403)
    chamar(client,'PUT','/templates/1',admin,{'nome':'Alterado'})
    chamar(client,'POST','/avaliacoes/1/pdf',admin,{'template_id':1},403)
    chamar(client,'POST','/avaliacoes/1/pdf',outro,{'template_id':1},403)
    p=chamar(client,'POST','/avaliacoes/1/pdf',autor,{'template_id':1})
    assert b64decode(p['pdf_base64']).startswith(b'%PDF-')
    chamar(client,'DELETE','/templates/1',autor,status=403)
    chamar(client,'DELETE','/templates/1',admin)
    chamar(client,'POST','/avaliacoes/1/pdf',autor,{'template_id':1},404)
