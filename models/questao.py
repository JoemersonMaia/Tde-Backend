from models import db


class Questao(db.Model):
    __tablename__ = 'questoes'
    id = db.Column(db.Integer, primary_key=True)
    tipo = db.Column(db.String(20), nullable=False)
    dificuldade = db.Column(db.String(10), nullable=False)
    descricao = db.Column(db.Text, nullable=False)
    disciplina_id = db.Column(db.Integer, db.ForeignKey('disciplinas.id', ondelete='RESTRICT'), nullable=False, index=True)
    autor_id = db.Column(db.Integer, db.ForeignKey('usuarios.id', ondelete='RESTRICT'), nullable=False, index=True)
    quantidade_opcoes = db.Column(db.Integer, nullable=False, default=0)
    opcoes = db.Column(db.JSON, nullable=False, default=list)
    resposta_correta = db.Column(db.Integer, nullable=True)  # Numeração começa em 1.
    ja_utilizada = db.Column(db.Boolean, nullable=False, default=False)
    __table_args__ = (db.CheckConstraint("tipo IN ('aberta','multipla_escolha')", name='ck_questoes_tipo'),
        db.CheckConstraint("dificuldade IN ('facil','media','dificil')", name='ck_questoes_dificuldade'),
        db.CheckConstraint("(tipo='aberta' AND quantidade_opcoes=0 AND resposta_correta IS NULL) OR (tipo='multipla_escolha' AND quantidade_opcoes>=2 AND resposta_correta IS NOT NULL AND resposta_correta BETWEEN 1 AND quantidade_opcoes)", name='ck_questoes_opcoes'))

    def to_dict(self):
        return {'id': self.id, 'tipo': self.tipo, 'dificuldade': self.dificuldade,
                'descricao': self.descricao, 'disciplina_id': self.disciplina_id,
                'autor_id': self.autor_id, 'quantidade_opcoes': self.quantidade_opcoes,
                'opcoes': self.opcoes, 'resposta_correta': self.resposta_correta,
                'ja_utilizada': self.ja_utilizada}
