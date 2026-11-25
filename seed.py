"""Dados fictícios para demonstração. Nunca use as credenciais de exemplo em produção."""
import json
from pathlib import Path
from decimal import Decimal
from datetime import date
from app import create_app
from models import db
from models.usuario import Usuario
from models.curso import Curso
from models.disciplina import Disciplina
from models.questao import Questao
from models.avaliacao import Avaliacao, AvaliacaoQuestao
from models.template import Template


def popular_banco():
    app = create_app()
    with app.app_context():
        usuarios = {}
        for e, nome, tipo, senha in [('admin@email.com','Administrador do Sistema','admin','admin123'),
                                     ('joao@email.com','João Silva','autor','autor123'),
                                     ('maria@email.com','Maria Oliveira','autor','autor456')]:
            u = Usuario.query.filter_by(email=e).first()
            if u is None:
                u = Usuario(email=e, nome=nome, tipo=tipo)
                u.definir_senha(senha)
                db.session.add(u)
            usuarios[e] = u
        curso = Curso.query.filter_by(nome='Análise e Desenvolvimento de Sistemas').first()
        if curso is None:
            curso = Curso(nome='Análise e Desenvolvimento de Sistemas', descricao='Curso de tecnologia', formato='presencial')
            db.session.add(curso)
            db.session.flush()
        disciplina = Disciplina.query.filter_by(nome='Programação Backend', curso_id=curso.id).first()
        if disciplina is None:
            disciplina = Disciplina(nome='Programação Backend', descricao='APIs REST e persistência', carga_horaria=80, turno='noturno', curso_id=curso.id)
            db.session.add(disciplina)
            db.session.flush()
        joao = usuarios['joao@email.com']
        for u in usuarios.values():
            if curso not in u.cursos:
                u.cursos.append(curso)
            if disciplina not in u.disciplinas:
                u.disciplinas.append(disciplina)
        db.session.flush()
        exemplos = [dict(tipo='multipla_escolha', dificuldade='facil', descricao='Qual método HTTP é normalmente usado para criar um recurso?', quantidade_opcoes=4, opcoes=['GET','POST','DELETE','HEAD'], resposta_correta=2),
                    dict(tipo='aberta', dificuldade='media', descricao='Explique a função do token JWT no controle de acesso a uma API.', quantidade_opcoes=0, opcoes=[], resposta_correta=None)]
        questoes = []
        for campos in exemplos:
            q = Questao.query.filter_by(descricao=campos['descricao'], disciplina_id=disciplina.id, autor_id=joao.id).first()
            if q is None:
                q = Questao(**campos, disciplina_id=disciplina.id, autor_id=joao.id)
                db.session.add(q)
            questoes.append(q)
        db.session.flush()
        a = Avaliacao.query.filter_by(autor_id=joao.id, disciplina_id=disciplina.id, semestre='2026.2', tipo='AV2', data_avaliacao=date(2026,12,1)).first()
        if a is None:
            a = Avaliacao(curso_id=curso.id, disciplina_id=disciplina.id, autor_id=joao.id, semestre='2026.2', docente=joao.nome,
                          data_avaliacao=date(2026,12,1), tipo='AV2', valor=Decimal('10.00'), quantidade_multipla_escolha=1, quantidade_abertas=1)
            for i, q in enumerate(questoes, 1):
                q.ja_utilizada = True
                a.itens.append(AvaliacaoQuestao(questao_id=q.id, valor=Decimal('5.00'), ordem=i))
            db.session.add(a)
        for nome, arquivo in [('Clássico','classico.json'),('Adaptado','adaptado.json')]:
            if not Template.query.filter_by(nome_arquivo=arquivo).first():
                config = json.loads((Path(__file__).parent / 'templates_pdf' / arquivo).read_text(encoding='utf-8'))
                db.session.add(Template(nome=nome, nome_arquivo=arquivo, configuracao=config))
        db.session.commit()
        print('Banco populado com usuários, curso, disciplina, questões, avaliação e templates de exemplo.')


if __name__ == '__main__':
    popular_banco()
