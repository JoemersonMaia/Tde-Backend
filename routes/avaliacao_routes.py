from flask import Blueprint
from controllers.avaliacao_controller import AvaliacaoController as C
from utils.jwt_utils import token_required

avaliacao_bp = Blueprint('avaliacoes', __name__)
for url, method, func, endpoint in [
    ('/avaliacoes','POST',C.criar,'criar'),
    ('/avaliacoes','GET',C.listar,'listar'),
    ('/avaliacoes/disciplina/<int:disciplina_id>','GET',C.listar,'listar_disciplina'),
    ('/avaliacoes/autor/<int:autor_id>','GET',C.listar,'listar_autor'),
    ('/avaliacoes/disciplina/<int:disciplina_id>/autor/<int:autor_id>','GET',C.listar,'listar_disciplina_autor'),
    ('/avaliacoes/<int:id_>','PUT',C.atualizar,'atualizar'),
    ('/avaliacoes/<int:id_>','DELETE',C.remover,'remover'),
    ('/avaliacoes/<int:id_>/questoes','PUT',C.associar,'associar'),
    ('/avaliacoes/<int:id_>/pdf','POST',C.pdf,'pdf'),
]:
    avaliacao_bp.add_url_rule(url, endpoint=endpoint, view_func=token_required(func), methods=[method])
