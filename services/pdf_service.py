"""Gera um PDF em memória a partir de um template JSON cadastrado."""
from io import BytesIO
from base64 import b64encode
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from models.avaliacao import Avaliacao
from models.template import Template
from models.curso import Curso
from models.disciplina import Disciplina
from utils.validacao import objeto, inteiro, obter
from utils.exceptions import SemPermissao


class PdfService:
    @staticmethod
    def gerar(id_, dados, usuario):
        a = obter(Avaliacao, id_)
        if usuario.id != a.autor_id or usuario.tipo != 'autor':
            raise SemPermissao('Somente o próprio autor pode gerar o PDF da avaliação')
        objeto(dados)
        t = obter(Template, inteiro(dados.get('template_id'), 'template_id'))
        cfg = t.configuracao
        curso, disciplina = obter(Curso, a.curso_id), obter(Disciplina, a.disciplina_id)
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=45, rightMargin=45, topMargin=48, bottomMargin=55,
                                title=f'Avaliação {a.tipo} - {disciplina.nome}', author=a.docente)
        tam = cfg['tamanho_fonte']
        cor = colors.HexColor(cfg['cor'])
        normal = ParagraphStyle('normal', fontName='Helvetica', fontSize=tam, leading=tam+4, spaceAfter=6)
        titulo = ParagraphStyle('titulo', parent=normal, fontName='Helvetica-Bold', fontSize=tam+5, leading=tam+8, textColor=cor, alignment=1)
        cab = ParagraphStyle('cab', parent=normal, fontName='Helvetica-Bold', alignment=1)
        story = []
        def p(texto, estilo=normal):
            return Paragraph(escape(str(texto)).replace('\n','<br/>'), estilo)
        story.extend([p(cfg['instituicao'], cab), p(cfg['titulo'], titulo),
                      p(f'{curso.nome} | {disciplina.nome} | Semestre: {a.semestre}'),
                      p(f'Docente: {a.docente} | Tipo: {a.tipo} | Valor: {a.valor:.2f}'),
                      p(f'Data: {a.data_avaliacao.strftime("%d/%m/%Y")} | Elaboração: {a.data_elaboracao.strftime("%d/%m/%Y")}'),
                      p('Aluno(a): __________________________________________________'), Spacer(1, 12)])
        for item in a.itens:
            q = item.questao
            # Não imprime gabarito na avaliação dos alunos.
            story.append(p(f'{item.ordem}. ({item.valor:.2f} ponto(s)) {q.descricao}'))
            if q.tipo == 'multipla_escolha':
                for i, opcao in enumerate(q.opcoes):
                    story.append(p(f'{chr(65+i)}) {opcao}'))
            else:
                for _ in range(cfg['linhas_abertas']):
                    story.append(HRFlowable(width='100%', thickness=0.5, color=colors.HexColor('#666666'), spaceBefore=tam+4, spaceAfter=5))
            story.append(Spacer(1, 8))
        def rodape(canvas, doc):
            canvas.saveState()
            canvas.setFont('Helvetica', 8)
            canvas.setFillColor(cor)
            canvas.drawString(45, 32, cfg['rodape'][:100])
            canvas.drawRightString(A4[0]-45, 32, f'Página {doc.page}')
            canvas.restoreState()
        doc.build(story, onFirstPage=rodape, onLaterPages=rodape)
        return {'nome_arquivo': f'avaliacao_{a.id}.pdf', 'mime_type': 'application/pdf',
                'template_id': t.id, 'pdf_base64': b64encode(buffer.getvalue()).decode('ascii')}
