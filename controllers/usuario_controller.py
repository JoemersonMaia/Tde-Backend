from flask import request, jsonify
from services.usuario_service import UsuarioService


class UsuarioController:
    @staticmethod
    def criar():
        u = UsuarioService.criar_usuario(request.get_json(silent=True), request.usuario_atual)
        return jsonify(mensagem='Usuário criado com sucesso', usuario=u.to_dict()), 201

    @staticmethod
    def listar():
        return jsonify(UsuarioService.listar_usuarios(request.usuario_atual)), 200

    @staticmethod
    def atualizar(id_):
        u = UsuarioService.atualizar_usuario(id_, request.get_json(silent=True), request.usuario_atual)
        return jsonify(mensagem='Usuário atualizado com sucesso', usuario=u.to_dict()), 200

    @staticmethod
    def remover(id_):
        UsuarioService.remover_usuario(id_, request.usuario_atual)
        return jsonify(mensagem='Usuário removido com sucesso'), 200

    @staticmethod
    def resetar(id_):
        UsuarioService.resetar_senha(id_, request.usuario_atual)
        return jsonify(mensagem='Senha resetada para a senha padrão'), 200

    @staticmethod
    def associar_cursos(id_):
        u = UsuarioService.associar_cursos(id_, request.get_json(silent=True), request.usuario_atual)
        return jsonify(usuario=u.to_dict()), 200

    @staticmethod
    def associar_disciplinas(id_):
        u = UsuarioService.associar_disciplinas(id_, request.get_json(silent=True), request.usuario_atual)
        return jsonify(usuario=u.to_dict()), 200
