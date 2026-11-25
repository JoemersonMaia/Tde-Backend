from flask import request, jsonify
from services.avaliacao_service import AvaliacaoService
from services.pdf_service import PdfService
from utils.paginacao import parametro_inteiro


class AvaliacaoController:
    @staticmethod
    def criar():
        a = AvaliacaoService.criar(request.get_json(silent=True), request.usuario_atual)
        return jsonify(avaliacao=a.to_dict()), 201

    @staticmethod
    def listar(disciplina_id=None, autor_id=None):
        disciplina_id = disciplina_id if disciplina_id is not None else parametro_inteiro('disciplina_id')
        autor_id = autor_id if autor_id is not None else parametro_inteiro('autor_id')
        return jsonify(AvaliacaoService.listar(request.usuario_atual, disciplina_id, autor_id)), 200

    @staticmethod
    def atualizar(id_):
        a = AvaliacaoService.atualizar(id_, request.get_json(silent=True), request.usuario_atual)
        return jsonify(avaliacao=a.to_dict()), 200

    @staticmethod
    def associar(id_):
        a = AvaliacaoService.associar_questoes(id_, request.get_json(silent=True), request.usuario_atual)
        return jsonify(avaliacao=a.to_dict()), 200

    @staticmethod
    def remover(id_):
        AvaliacaoService.remover(id_, request.usuario_atual)
        return jsonify(mensagem='Avaliação removida com sucesso'), 200

    @staticmethod
    def pdf(id_):
        return jsonify(PdfService.gerar(id_, request.get_json(silent=True), request.usuario_atual)), 200
