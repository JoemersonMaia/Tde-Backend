from models import db


class Disciplina(db.Model):
    __tablename__ = 'disciplinas'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    descricao = db.Column(db.Text, nullable=False)
    carga_horaria = db.Column(db.Integer, nullable=False)
    turno = db.Column(db.String(20), nullable=False)
    curso_id = db.Column(db.Integer, db.ForeignKey('cursos.id', ondelete='RESTRICT'), nullable=False, index=True)
    __table_args__ = (db.CheckConstraint('carga_horaria > 0', name='ck_disciplinas_carga'),
                      db.CheckConstraint("turno IN ('vespertino','noturno')", name='ck_disciplinas_turno'))

    def to_dict(self):
        return {'id': self.id, 'nome': self.nome, 'descricao': self.descricao,
                'carga_horaria': self.carga_horaria, 'turno': self.turno, 'curso_id': self.curso_id}
