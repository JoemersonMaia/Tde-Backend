from flask import request, jsonify
from services.curso_service import CursoService
from utils.paginacao import parametro_inteiro


class CursoController:
    @staticmethod
    def criar():
        item = CursoService.criar(request.get_json(silent=True), request.usuario_atual)
        return jsonify(curso=item.to_dict()), 201

    @staticmethod
    def listar():
        return jsonify(CursoService.listar()), 200

    @staticmethod
    def atualizar(id_):
        item = CursoService.atualizar(id_, request.get_json(silent=True), request.usuario_atual)
        return jsonify(curso=item.to_dict()), 200

    @staticmethod
    def remover(id_):
        CursoService.remover(id_, request.usuario_atual)
        return jsonify(mensagem='Recurso removido com sucesso'), 200
