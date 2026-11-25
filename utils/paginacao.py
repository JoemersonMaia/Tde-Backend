from flask import request
from utils.exceptions import ErroValidacao


def parametro_inteiro(nome, padrao=None, maximo=2147483647):
    bruto = request.args.get(nome)
    if bruto is None:
        return padrao
    try:
        valor = int(bruto)
    except (TypeError, ValueError):
        raise ErroValidacao(f'{nome}: informe um número inteiro positivo')
    if not 1 <= valor <= maximo:
        raise ErroValidacao(f'{nome}: deve estar entre 1 e {maximo}')
    return valor


def paginar(query, chave, serializar=None):
    pagina = parametro_inteiro('pagina', 1, 1000000)
    limite = parametro_inteiro('limite', 10, 100)
    # COUNT, LIMIT e OFFSET executados pelo banco; nunca pagina uma lista Python.
    p = query.paginate(page=pagina, per_page=limite, max_per_page=100, error_out=False)
    serializar = serializar or (lambda obj: obj.to_dict())
    return {chave: [serializar(i) for i in p.items], 'pagina': p.page, 'limite': p.per_page,
            'total': p.total, 'total_paginas': p.pages,
            'tem_proxima': p.has_next, 'tem_anterior': p.has_prev}
