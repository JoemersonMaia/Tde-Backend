from flask import request, jsonify
from services.questao_service import QuestaoService
from utils.paginacao import parametro_inteiro


class QuestaoController:
    @staticmethod
    def criar():
        item = QuestaoService.criar(request.get_json(silent=True), request.usuario_atual)
        return jsonify(questao=item.to_dict()), 201

    @staticmethod
    def listar(disciplina_id):
        return jsonify(QuestaoService.listar(disciplina_id, request.usuario_atual)), 200

    @staticmethod
    def atualizar(id_):
        item = QuestaoService.atualizar(id_, request.get_json(silent=True), request.usuario_atual)
        return jsonify(questao=item.to_dict()), 200

    @staticmethod
    def remover(id_):
        QuestaoService.remover(id_, request.usuario_atual)
        return jsonify(mensagem='Recurso removido com sucesso'), 200
