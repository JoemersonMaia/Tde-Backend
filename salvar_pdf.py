"""Converte a resposta JSON do endpoint PDF em arquivo .pdf."""
from pathlib import Path
import sys
import json
import base64

if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Uso: python salvar_pdf.py resposta_pdf.json')
    r = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
    conteudo = base64.b64decode(r['pdf_base64'], validate=True)
    if not conteudo.startswith(b'%PDF-'):
        raise SystemExit('Resposta não contém um PDF válido')
    nome = Path(r['nome_arquivo']).name
    if not nome.endswith('.pdf'):
        raise SystemExit('Nome de arquivo inválido')
    Path(nome).write_bytes(conteudo)
    print('PDF salvo:', nome)
