from flask import Blueprint
from controllers.usuario_controller import UsuarioController as C
from utils.jwt_utils import token_required

usuario_bp = Blueprint('usuarios', __name__)
usuario_bp.add_url_rule('/usuarios', view_func=token_required(C.criar), methods=['POST'])
usuario_bp.add_url_rule('/usuarios', view_func=token_required(C.listar), methods=['GET'])
usuario_bp.add_url_rule('/usuarios/<int:id_>', view_func=token_required(C.atualizar), methods=['PUT'])
usuario_bp.add_url_rule('/usuarios/<int:id_>', view_func=token_required(C.remover), methods=['DELETE'])
usuario_bp.add_url_rule('/usuarios/<int:id_>/reset-senha', view_func=token_required(C.resetar), methods=['POST'])
usuario_bp.add_url_rule('/usuarios/<int:id_>/cursos', view_func=token_required(C.associar_cursos), methods=['PUT'])
usuario_bp.add_url_rule('/usuarios/<int:id_>/disciplinas', view_func=token_required(C.associar_disciplinas), methods=['PUT'])
