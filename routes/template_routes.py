from flask import Blueprint
from controllers.template_controller import TemplateController
from utils.jwt_utils import token_required

template_bp = Blueprint("templates", __name__)

template_bp.add_url_rule("/templates", endpoint="criar_0", view_func=token_required(TemplateController.criar), methods=["POST"])
template_bp.add_url_rule("/templates", endpoint="listar_1", view_func=token_required(TemplateController.listar), methods=["GET"])
template_bp.add_url_rule("/templates/<int:id_>", endpoint="atualizar_2", view_func=token_required(TemplateController.atualizar), methods=["PUT"])
template_bp.add_url_rule("/templates/<int:id_>", endpoint="remover_3", view_func=token_required(TemplateController.remover), methods=["DELETE"])
