from flask import Blueprint
from controllers.curso_controller import CursoController
from utils.jwt_utils import token_required

curso_bp = Blueprint("cursos", __name__)

curso_bp.add_url_rule("/cursos", endpoint="criar_0", view_func=token_required(CursoController.criar), methods=["POST"])
curso_bp.add_url_rule("/cursos", endpoint="listar_1", view_func=token_required(CursoController.listar), methods=["GET"])
curso_bp.add_url_rule("/cursos/<int:id_>", endpoint="atualizar_2", view_func=token_required(CursoController.atualizar), methods=["PUT"])
curso_bp.add_url_rule("/cursos/<int:id_>", endpoint="remover_3", view_func=token_required(CursoController.remover), methods=["DELETE"])
