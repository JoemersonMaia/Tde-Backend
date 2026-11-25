from flask import request, jsonify
from services.template_service import TemplateService
from utils.paginacao import parametro_inteiro


class TemplateController:
    @staticmethod
    def criar():
        item = TemplateService.criar(request.get_json(silent=True), request.usuario_atual)
        return jsonify(template=item.to_dict()), 201

    @staticmethod
    def listar():
        return jsonify(TemplateService.listar()), 200

    @staticmethod
    def atualizar(id_):
        item = TemplateService.atualizar(id_, request.get_json(silent=True), request.usuario_atual)
        return jsonify(template=item.to_dict()), 200

    @staticmethod
    def remover(id_):
        TemplateService.remover(id_, request.usuario_atual)
        return jsonify(mensagem='Recurso removido com sucesso'), 200
