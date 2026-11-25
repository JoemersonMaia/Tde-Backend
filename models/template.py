from models import db


class Template(db.Model):
    __tablename__ = 'templates'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    nome_arquivo = db.Column(db.String(120), nullable=False)
    # Conteúdo JSON do arquivo de template, persistido junto aos metadados.
    configuracao = db.Column(db.JSON, nullable=False)

    def to_dict(self):
        return {'id': self.id, 'nome': self.nome, 'nome_arquivo': self.nome_arquivo,
                'configuracao': self.configuracao}
