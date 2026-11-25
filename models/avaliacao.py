from datetime import date
from models import db

TIPOS_AVALIACAO = tuple(base + sufixo for base in ('AV1', 'AV2', 'FINAL')
                       for sufixo in ('', '-SEGUNDA-CHAMADA', '-ADAPTADA', '-ADAPTADA-SEGUNDA-CHAMADA'))


class Avaliacao(db.Model):
    __tablename__ = 'avaliacoes'
    id = db.Column(db.Integer, primary_key=True)
    curso_id = db.Column(db.Integer, db.ForeignKey('cursos.id', ondelete='RESTRICT'), nullable=False, index=True)
    disciplina_id = db.Column(db.Integer, db.ForeignKey('disciplinas.id', ondelete='RESTRICT'), nullable=False, index=True)
    autor_id = db.Column(db.Integer, db.ForeignKey('usuarios.id', ondelete='RESTRICT'), nullable=False, index=True)
    semestre = db.Column(db.String(30), nullable=False)
    docente = db.Column(db.String(120), nullable=False)
    data_avaliacao = db.Column(db.Date, nullable=False)
    data_elaboracao = db.Column(db.Date, nullable=False, default=date.today)
    tipo = db.Column(db.String(40), nullable=False)
    valor = db.Column(db.Numeric(10, 2), nullable=False)
    quantidade_multipla_escolha = db.Column(db.Integer, nullable=False)
    quantidade_abertas = db.Column(db.Integer, nullable=False)
    itens = db.relationship('AvaliacaoQuestao', cascade='all, delete-orphan', order_by='AvaliacaoQuestao.ordem')
    __table_args__ = (db.CheckConstraint('valor > 0', name='ck_avaliacoes_valor'),
                      db.CheckConstraint('quantidade_multipla_escolha >= 0 AND quantidade_abertas >= 0', name='ck_avaliacoes_quantidades'),
                      db.CheckConstraint('tipo IN (' + ','.join(repr(t) for t in TIPOS_AVALIACAO) + ')', name='ck_avaliacoes_tipo'))

    def to_dict(self, incluir_questoes=True):
        result = {'id': self.id, 'curso_id': self.curso_id, 'disciplina_id': self.disciplina_id,
                  'autor_id': self.autor_id, 'semestre': self.semestre, 'docente': self.docente,
                  'data_avaliacao': self.data_avaliacao.isoformat(), 'data_elaboracao': self.data_elaboracao.isoformat(),
                  'tipo': self.tipo, 'valor': float(self.valor),
                  'quantidade_multipla_escolha': self.quantidade_multipla_escolha,
                  'quantidade_abertas': self.quantidade_abertas}
        if incluir_questoes:
            result['questoes'] = [item.to_dict() for item in self.itens]
        return result


class AvaliacaoQuestao(db.Model):
    __tablename__ = 'avaliacao_questoes'
    avaliacao_id = db.Column(db.Integer, db.ForeignKey('avaliacoes.id', ondelete='CASCADE'), primary_key=True)
    questao_id = db.Column(db.Integer, db.ForeignKey('questoes.id', ondelete='RESTRICT'), primary_key=True, index=True)
    valor = db.Column(db.Numeric(10, 2), nullable=False)
    ordem = db.Column(db.Integer, nullable=False)
    questao = db.relationship('Questao')
    __table_args__ = (db.CheckConstraint('valor > 0', name='ck_avaliacao_questoes_valor'),)

    def to_dict(self):
        return {'questao_id': self.questao_id, 'valor': float(self.valor), 'ordem': self.ordem}
