from flask import request, jsonify
from services.disciplina_service import DisciplinaService
from utils.paginacao import parametro_inteiro


class DisciplinaController:
    @staticmethod
    def criar():
        item = DisciplinaService.criar(request.get_json(silent=True), request.usuario_atual)
        return jsonify(disciplina=item.to_dict()), 201

    @staticmethod
    def listar(curso_id=None):
        return jsonify(DisciplinaService.listar(curso_id if curso_id is not None else parametro_inteiro("curso_id"))), 200

    @staticmethod
    def atualizar(id_):
        item = DisciplinaService.atualizar(id_, request.get_json(silent=True), request.usuario_atual)
        return jsonify(disciplina=item.to_dict()), 200

    @staticmethod
    def remover(id_):
        DisciplinaService.remover(id_, request.usuario_atual)
        return jsonify(mensagem='Recurso removido com sucesso'), 200
