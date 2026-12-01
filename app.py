"""API REST - TDE1, TDE2 e AV2. Factory Flask, SQLAlchemy e MVC."""
import os
from flask import Flask, jsonify
from sqlalchemy import event
from werkzeug.exceptions import HTTPException
from config import Config
from models import db
from models import usuario, curso, disciplina, questao, avaliacao, template
from utils.exceptions import ErroApi
from utils.jwt_utils import token_required
from routes.auth_routes import auth_bp
from routes.usuario_routes import usuario_bp
from routes.curso_routes import curso_bp
from routes.disciplina_routes import disciplina_bp
from routes.questao_routes import questao_bp
from routes.avaliacao_routes import avaliacao_bp
from routes.template_routes import template_bp


def create_app(config_class=Config):
    app = Flask(__name__, static_folder=None)
    app.config.from_object(config_class)
    if not app.config.get('SQLALCHEMY_DATABASE_URI'):
        raise RuntimeError('Configure DATABASE_URL no arquivo .env')
    if not app.config.get('JWT_SECRET_KEY'):
        raise RuntimeError('Configure JWT_SECRET_KEY no arquivo .env')
    app.config['MAX_CONTENT_LENGTH'] = 2 * 1024 * 1024
    app.config['PROVIDE_AUTOMATIC_OPTIONS'] = False
    db.init_app(app)
    for bp in (auth_bp, usuario_bp, curso_bp, disciplina_bp, questao_bp, avaliacao_bp, template_bp):
        app.register_blueprint(bp)

    @app.get('/')
    @token_required
    def index():
        return jsonify(mensagem='API de Gestão de Avaliações', versao='TDE2/AV2')

    @app.errorhandler(ErroApi)
    def tratar_erro_api(erro):
        db.session.rollback()
        return jsonify(erro=erro.mensagem), erro.status_code

    @app.errorhandler(HTTPException)
    def erro_http(erro):
        db.session.rollback()
        return jsonify(erro=erro.name), erro.code

    @app.errorhandler(500)
    def erro_500(erro):
        db.session.rollback()
        return jsonify(erro='Erro interno do servidor'), 500

    with app.app_context():
        if db.engine.dialect.name == 'sqlite':
            @event.listens_for(db.engine, 'connect')
            def ativar_fk(conexao, _):
                cursor = conexao.cursor()
                cursor.execute('PRAGMA foreign_keys=ON')
                cursor.close()
        db.create_all()
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(host='127.0.0.1', port=int(os.getenv('PORT', '5000')), debug=app.config['DEBUG'])
