from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from models import db


class TipoUsuario:
    ADMIN = 'admin'
    AUTOR = 'autor'
    VALORES = (ADMIN, AUTOR)


usuario_cursos = db.Table('usuario_cursos',
    db.Column('usuario_id', db.Integer, db.ForeignKey('usuarios.id', ondelete='CASCADE'), primary_key=True),
    db.Column('curso_id', db.Integer, db.ForeignKey('cursos.id', ondelete='RESTRICT'), primary_key=True))
usuario_disciplinas = db.Table('usuario_disciplinas',
    db.Column('usuario_id', db.Integer, db.ForeignKey('usuarios.id', ondelete='CASCADE'), primary_key=True),
    db.Column('disciplina_id', db.Integer, db.ForeignKey('disciplinas.id', ondelete='RESTRICT'), primary_key=True))


class Usuario(db.Model):
    __tablename__ = 'usuarios'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    email = db.Column(db.String(120), nullable=False, unique=True, index=True)
    nome = db.Column(db.String(120), nullable=False)
    tipo = db.Column(db.String(20), nullable=False, default=TipoUsuario.AUTOR)
    senha_hash = db.Column(db.String(255), nullable=False)
    data_criacao = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    cursos = db.relationship('Curso', secondary=usuario_cursos, order_by='Curso.id')
    disciplinas = db.relationship('Disciplina', secondary=usuario_disciplinas, order_by='Disciplina.id')
    __table_args__ = (db.CheckConstraint("tipo IN ('admin', 'autor')", name='ck_usuarios_tipo'), {'sqlite_autoincrement': True})

    def definir_senha(self, senha_texto_plano):
        self.senha_hash = generate_password_hash(senha_texto_plano)

    def verificar_senha(self, senha_texto_plano):
        return check_password_hash(self.senha_hash, senha_texto_plano)

    @property
    def is_admin(self):
        return self.tipo == TipoUsuario.ADMIN

    def to_dict(self):
        # Mantém os campos da API original e nunca retorna senha ou hash.
        return {'id': self.id, 'email': self.email, 'nome': self.nome,
                'tipo': self.tipo, 'data_criacao': self.data_criacao.isoformat(),
                'curso_ids': [c.id for c in self.cursos],
                'disciplina_ids': [d.id for d in self.disciplinas]}
