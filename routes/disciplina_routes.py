from flask import Blueprint
from controllers.disciplina_controller import DisciplinaController
from utils.jwt_utils import token_required

disciplina_bp = Blueprint("disciplinas", __name__)

disciplina_bp.add_url_rule("/disciplinas", endpoint="criar_0", view_func=token_required(DisciplinaController.criar), methods=["POST"])
disciplina_bp.add_url_rule("/disciplinas", endpoint="listar_1", view_func=token_required(DisciplinaController.listar), methods=["GET"])
disciplina_bp.add_url_rule("/disciplinas/<int:id_>", endpoint="atualizar_2", view_func=token_required(DisciplinaController.atualizar), methods=["PUT"])
disciplina_bp.add_url_rule("/disciplinas/<int:id_>", endpoint="remover_3", view_func=token_required(DisciplinaController.remover), methods=["DELETE"])
disciplina_bp.add_url_rule("/cursos/<int:curso_id>/disciplinas", endpoint="listar_4", view_func=token_required(DisciplinaController.listar), methods=["GET"])
