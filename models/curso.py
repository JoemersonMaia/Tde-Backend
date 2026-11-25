from models import db


class Curso(db.Model):
    __tablename__ = 'cursos'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    descricao = db.Column(db.Text, nullable=False)
    formato = db.Column(db.String(20), nullable=False)
    __table_args__ = (db.CheckConstraint("formato IN ('presencial','ead','semi-presencial')", name='ck_cursos_formato'),)

    def to_dict(self):
        return {'id': self.id, 'nome': self.nome, 'descricao': self.descricao, 'formato': self.formato}
