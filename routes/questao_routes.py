from flask import Blueprint
from controllers.questao_controller import QuestaoController
from utils.jwt_utils import token_required

questao_bp = Blueprint("questoes", __name__)

questao_bp.add_url_rule("/questoes", endpoint="criar_0", view_func=token_required(QuestaoController.criar), methods=["POST"])
questao_bp.add_url_rule("/disciplinas/<int:disciplina_id>/questoes", endpoint="listar_1", view_func=token_required(QuestaoController.listar), methods=["GET"])
questao_bp.add_url_rule("/questoes/<int:id_>", endpoint="atualizar_2", view_func=token_required(QuestaoController.atualizar), methods=["PUT"])
questao_bp.add_url_rule("/questoes/<int:id_>", endpoint="remover_3", view_func=token_required(QuestaoController.remover), methods=["DELETE"])
