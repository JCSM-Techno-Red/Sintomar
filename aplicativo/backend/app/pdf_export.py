# -*- coding: utf-8 -*-
"""Geração de PDFs: laudo de diagnóstico e ficha do paciente.
Usa reportlab (Platypus) para montar documentos formatados, preservando o
mesmo conteúdo do exportador original da versão desktop (export.py), agora
em formato PDF em vez de texto puro."""
import io
from app.utils import inicial
from xml.sax.saxutils import escape
from pathlib import Path
from PIL import Image as PillowImage, ImageDraw
from reportlab.graphics.shapes import Image as DrawingImage
from datetime import datetime, timezone
from typing import List, Dict, Optional

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.graphics.shapes import Drawing, Rect, Circle, Ellipse, String, Polygon

from app.mapa_corporal import coordenada_pdf

# Paleta alinhada à identidade visual do site (petróleo/terracota)
COR_PETROLEO = colors.HexColor("#16415C")
COR_TERRACOTA = colors.HexColor("#B5562F")
COR_TEXTO = colors.HexColor("#0F172A")
COR_TEXTO_SUAVE = colors.HexColor("#5B5648")
COR_LINHA = colors.HexColor("#DDD7C9")
COR_FUNDO_TABELA = colors.HexColor("#F8F6F1")

_styles = getSampleStyleSheet()

ESTILO_TITULO = ParagraphStyle(
    "TituloSintomar", parent=_styles["Title"], fontName="Helvetica-Bold",
    fontSize=18, textColor=COR_PETROLEO, alignment=TA_LEFT, spaceAfter=2,
)
ESTILO_SUBTITULO = ParagraphStyle(
    "SubtituloSintomar", parent=_styles["Normal"], fontName="Helvetica",
    fontSize=9.5, textColor=COR_TEXTO_SUAVE, spaceAfter=14,
)
ESTILO_SECAO = ParagraphStyle(
    "SecaoSintomar", parent=_styles["Heading2"], fontName="Helvetica-Bold",
    fontSize=12.5, textColor=COR_PETROLEO, spaceBefore=16, spaceAfter=8,
)
ESTILO_CORPO = ParagraphStyle(
    "CorpoSintomar", parent=_styles["Normal"], fontName="Helvetica",
    fontSize=10, textColor=COR_TEXTO, leading=14.5,
)
ESTILO_SUBSECAO_CLINICA = ParagraphStyle(
    "SubsecaoClinica", parent=ESTILO_CORPO, fontName="Helvetica-Bold", keepWithNext=True,
)
ESTILO_RODAPE = ParagraphStyle(
    "RodapeSintomar", parent=_styles["Normal"], fontName="Helvetica-Oblique",
    fontSize=8, textColor=COR_TEXTO_SUAVE, alignment=TA_CENTER,
)
ESTILO_DESTAQUE_DOENCA = ParagraphStyle(
    "DestaqueDoenca", parent=_styles["Normal"], fontName="Helvetica-Bold",
    fontSize=13, textColor=COR_TEXTO,
)


def _cor_por_intensidade(intensidade: int) -> colors.Color:
    """Mesma escala de cores usada no mapa corporal do frontend (BodyMap.jsx),
    para que o laudo em PDF seja visualmente consistente com a tela."""
    if intensidade <= 0:
        return colors.HexColor("#8C8674")
    if intensidade <= 3:
        return colors.HexColor("#3F7D58")
    if intensidade <= 6:
        return colors.HexColor("#B8862C")
    if intensidade <= 8:
        return colors.HexColor("#D9822B")
    return colors.HexColor("#C0392B")


def _desenhar_silhueta(desenho: Drawing, origem_x: float, origem_y: float, escala: float):
    """Desenha uma silhueta humana simplificada (não realista), com
    proporções coerentes com o Mapa Corporal interativo do sistema (ombros
    mais largos que a cintura, quadris alargados, membros afunilados) —
    apenas para dar contexto visual aos marcadores de dor, sem pretensão
    anatômica exata."""
    linha = colors.HexColor("#C7C0AE")
    preenchimento = colors.HexColor("#F8F6F1")

    def r(x, y, w, h, rx=4):
        desenho.add(Rect(
            origem_x + x * escala, origem_y - (y + h) * escala, w * escala, h * escala,
            rx=rx * escala, ry=rx * escala, fillColor=preenchimento, strokeColor=linha, strokeWidth=0.6,
        ))

    def e(cx, cy, rx, ry):
        desenho.add(Ellipse(
            origem_x + cx * escala, origem_y - cy * escala, rx * escala, ry * escala,
            fillColor=preenchimento, strokeColor=linha, strokeWidth=0.6,
        ))

    def p(pontos):
        flat = []
        for x, y in pontos:
            flat.extend([origem_x + x * escala, origem_y - y * escala])
        desenho.add(Polygon(points=flat, fillColor=preenchimento, strokeColor=linha, strokeWidth=0.6))

    e(60, 10, 13, 13)                  # cabeça
    r(52, 18, 16, 10, 5)               # pescoço
    # tronco: ombros (38-82) mais largos que a cintura (58-62), quadril alarga de novo
    p([(38, 26), (82, 26), (90, 36), (80, 58), (86, 74), (34, 74), (40, 58), (30, 36)])
    p([(30, 28), (12, 32), (6, 88), (22, 90)])                 # braço esquerdo (afunilado)
    p([(90, 28), (108, 32), (114, 88), (98, 90)])              # braço direito (afunilado)
    e(14, 92, 7, 8)                    # mão esquerda
    e(106, 92, 7, 8)                   # mão direita
    p([(38, 74), (60, 74), (56, 140), (40, 140)])              # perna esquerda (afunilada)
    p([(62, 74), (84, 74), (82, 140), (66, 140)])              # perna direita (afunilada)
    r(36, 138, 20, 9, 5)               # pé esquerdo
    r(64, 138, 20, 9, 5)               # pé direito


def _imagem_mapa_v05(regioes):
    """Compõe as vistas salvas usando a mesma escala da interface (300 x 510)."""
    imagens = Path(__file__).resolve().parents[2] / "frontend/src/assets/corpo"
    grupos = {}
    for regiao in regioes:
        modelo, vista = regiao.get("modelo"), regiao.get("vista")
        if modelo not in ("masculino", "feminino") or vista not in ("frontal", "posterior"):
            return None  # Histórico anterior usa o renderizador original.
        grupos.setdefault((modelo, vista), []).append(regiao)
    if not grupos:
        return None
    painel = PillowImage.new("RGB", (300 * len(grupos), 540), "white")
    desenho = ImageDraw.Draw(painel)
    for indice, ((modelo, vista), itens) in enumerate(grupos.items()):
        inicio = indice * 300
        lado = "frente" if vista == "frontal" else "costas"
        with PillowImage.open(imagens / f"{modelo}-{lado}.png") as original:
            figura = original.convert("RGBA").resize((300, 510), PillowImage.Resampling.LANCZOS)
        painel.paste(figura, (inicio, 0), figura)
        desenho.text((inicio + 150, 518), f"{modelo.capitalize()} - {lado}", anchor="mt", fill="black")
        for item in itens:
            ponto = item.get("coordenadas") or {}
            x, y = ponto.get("x"), ponto.get("y")
            if isinstance(x, (int, float)) and isinstance(y, (int, float)) and 0 <= x < 300 and 0 <= y < 510:
                x += inicio
                cor = _cor_por_intensidade(item.get("intensidade", 0)).hexval()[2:]
                desenho.ellipse((x-5,y-5,x+5,y+5), fill="#" + cor, outline="white")
    return painel


def _desenhar_mapa_corporal(regioes: List[Dict]) -> Optional[Drawing]:
    """Gera dinamicamente (a partir das regiões marcadas) o diagrama do mapa
    corporal exibido no laudo, com um marcador colorido por região conforme a
    intensidade da dor informada. Não é uma imagem fixa — é redesenhada a
    cada geração de PDF a partir dos dados salvos no histórico."""
    if not regioes:
        return None

    imagem = _imagem_mapa_v05(regioes)
    if imagem is not None:
        escala = min(440 / imagem.width, 225 / imagem.height)
        largura, altura = imagem.width * escala, imagem.height * escala
        desenho = Drawing(largura, altura)
        desenho.add(DrawingImage(0, 0, largura, altura, imagem))
        return desenho

    largura, altura = 480, 190
    desenho = Drawing(largura, altura)
    escala = 1.35

    vistas_presentes = sorted({r.get("vista", "frontal") for r in regioes})
    origem_y = altura - 10
    origens_x = {}
    if len(vistas_presentes) == 1:
        origens_x[vistas_presentes[0]] = largura / 2 - 60 * escala
    else:
        origens_x["frontal"] = largura / 4 - 60 * escala
        origens_x["posterior"] = 3 * largura / 4 - 60 * escala

    for vista in vistas_presentes:
        ox = origens_x.get(vista, largura / 2 - 60 * escala)
        _desenhar_silhueta(desenho, ox, origem_y, escala)
        rotulo = "Frente" if vista == "frontal" else "Costas"
        desenho.add(String(ox + 60 * escala, origem_y - 176 * escala, rotulo,
                            fontSize=8, fillColor=colors.HexColor("#5B5648"), textAnchor="middle"))

    for regiao in regioes:
        vista = regiao.get("vista", "frontal")
        ox = origens_x.get(vista)
        if ox is None:
            continue
        ponto = coordenada_pdf(regiao.get("regiao_id", ""))
        if not ponto:
            continue
        x, y = ponto
        cor = _cor_por_intensidade(regiao.get("intensidade", 0))
        desenho.add(Circle(ox + x * escala, origem_y - y * escala, 4.2, fillColor=cor, strokeColor=colors.white, strokeWidth=0.8))

    # Legenda de cores
    legenda = [
        ("Leve", "#3F7D58"), ("Moderada", "#B8862C"), ("Intensa", "#D9822B"), ("Muito intensa", "#C0392B"),
    ]
    lx = 10
    ly = 8
    for texto, cor_hex in legenda:
        desenho.add(Circle(lx, ly, 3.5, fillColor=colors.HexColor(cor_hex), strokeColor=None))
        desenho.add(String(lx + 8, ly - 3, texto, fontSize=7.5, fillColor=colors.HexColor("#5B5648")))
        lx += 18 + len(texto) * 3.6

    return desenho


def gerar_png_mapa_corporal(mapa_corporal: List[Dict]) -> bytes:
    """Renderiza o mesmo diagrama do mapa corporal usado no laudo como um
    arquivo PNG independente, para o 'Histórico Visual' (download avulso da
    imagem de um atendimento). Gerado dinamicamente a partir dos dados
    salvos — reabrir o PNG mostra exatamente as mesmas marcações feitas
    pelo paciente naquele atendimento.

    Levanta RuntimeError se o backend de renderização (rlPyCairo/libcairo2)
    não estiver disponível no ambiente — ver requirements.txt.
    """
    imagem = _imagem_mapa_v05(mapa_corporal)
    if imagem is not None:
        buffer = io.BytesIO()
        imagem.save(buffer, format="PNG")
        return buffer.getvalue()
    from reportlab.graphics import renderPM  # import tardio: só é exigido por esta função

    desenho = _desenhar_mapa_corporal(mapa_corporal)
    if desenho is None:
        raise ValueError("Nenhuma região marcada no mapa corporal.")
    try:
        return renderPM.drawToString(desenho, fmt="PNG", dpi=200)
    except Exception as exc:  # pragma: no cover - depende de lib de sistema
        raise RuntimeError(
            "Renderização de PNG indisponível: instale a biblioteca de sistema "
            "libcairo2 (Debian/Ubuntu: `apt install libcairo2`) no servidor do backend."
        ) from exc


def _cabecalho(elementos, titulo: str, subtitulo: str):
    elementos.append(Paragraph("Sintomar", ESTILO_TITULO))
    elementos.append(Paragraph(escape(titulo), ESTILO_SUBTITULO))
    elementos.append(Paragraph(escape(subtitulo), ESTILO_SUBTITULO))
    elementos.append(HRFlowable(width="100%", color=COR_LINHA, thickness=1, spaceAfter=4))


def _rodape_disclaimer(elementos):
    elementos.append(Spacer(1, 18))
    elementos.append(HRFlowable(width="100%", color=COR_LINHA, thickness=0.6, spaceAfter=6))
    elementos.append(Paragraph(
        "Documento gerado automaticamente pelo Sintomar, ferramenta de apoio à decisão clínica. "
        "Não substitui avaliação médica profissional.",
        ESTILO_RODAPE,
    ))


def gerar_pdf_diagnostico(
    paciente_nome: str,
    sintomas: List[str],
    resultados: List[Dict],
    data_hora: Optional[datetime] = None,
    mapa_corporal: Optional[List[Dict]] = None,
    antropometria: Optional[Dict] = None,
    registro_clinico: Optional[Dict] = None,
) -> bytes:
    """Gera o PDF do laudo de um diagnóstico (sintomas + resultados)."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        topMargin=2 * cm, bottomMargin=2 * cm, leftMargin=2 * cm, rightMargin=2 * cm,
    )
    data_hora = data_hora or datetime.now()
    elementos = []

    _cabecalho(
        elementos,
        "Relatório de Diagnóstico por Sintomas",
        f"Paciente: {paciente_nome}  •  Avaliação em {data_hora.strftime('%d/%m/%Y às %H:%M %z').strip()}",
    )

    elementos.append(Paragraph("Sintomas avaliados", ESTILO_SECAO))
    elementos.append(Paragraph(
        f"{len(sintomas)} sintoma(s) selecionado(s): " + ", ".join(escape(inicial(s)) for s in sintomas),
        ESTILO_CORPO,
    ))

    if antropometria:
        elementos.append(Paragraph("Dados antropométricos", ESTILO_SECAO))
        for chave, titulo, unidade in [("peso_kg", "Peso", "kg"), ("altura_cm", "Altura", "cm"), ("imc", "IMC", "kg/m²")]:
            numero = antropometria.get(chave)
            valor = (f"{numero:.2f}".replace(".", ",") + " " + unidade) if numero is not None else "Não informado"
            elementos.append(Paragraph(f"{titulo}: {valor}", ESTILO_CORPO))

    if registro_clinico and registro_clinico.get("temperatura_c") is not None:
        temperatura = str(registro_clinico["temperatura_c"]).replace(".", ",")
        elementos.append(Paragraph(f"Temperatura corporal medida: {temperatura} °C", ESTILO_CORPO))
    if registro_clinico:
        caracterizacoes = registro_clinico.get("caracterizacao_sintomas") or []
        contexto = registro_clinico.get("contexto_clinico") or {}
        def texto_clinico(rotulo, valor):
            if valor is not None and valor != "":
                seguro = escape(str(valor)).replace("\n", "<br/>")
                elementos.append(Paragraph(f"<b>{rotulo}:</b> {seguro}", ESTILO_CORPO))

        texto_clinico("Idade no atendimento", registro_clinico.get("idade_no_atendimento"))
        glicemia=registro_clinico.get("glicemia")
        if glicemia:
            texto_clinico("Glicemia", f"{glicemia['valor']:g} mg/dL")
            for chave, rotulo in [("contexto","Contexto"),("tipo","Tipo de medição"),("horario","Data e hora da medição"),("observacoes","Observações da glicemia")]:
                texto_clinico(rotulo,glicemia.get(chave))
        if registro_clinico.get("sintomas_negados"):
            texto_clinico("Sintomas explicitamente negados", ", ".join(map(inicial, registro_clinico["sintomas_negados"])))
        if caracterizacoes:
            elementos.append(Paragraph("Caracterização dos sintomas", ESTILO_SECAO))
            elementos.append(Paragraph("Informações relatadas nesta avaliação, sem efeito na pontuação do motor.", ESTILO_CORPO))
            for item in caracterizacoes:
                elementos.append(Spacer(1, 7))
                elementos.append(Paragraph(escape(inicial(item['sintoma'])), ESTILO_SUBSECAO_CLINICA))
                for chave, rotulo in [("intensidade", "Intensidade (0–10)"), ("inicio", "Início"), ("duracao", "Duração"),
                    ("frequencia", "Frequência"), ("evolucao", "Evolução"), ("lateralidade", "Lateralidade"),
                    ("agravantes", "Fatores agravantes"), ("atenuantes", "Fatores atenuantes"), ("associados", "Sintomas associados"), ("observacoes", "Observações")]:
                    texto_clinico(rotulo, item.get(chave))
        if contexto:
            elementos.append(Paragraph("Contexto clínico declarado", ESTILO_SECAO))
            for chave, rotulo in [("alergias", "Alergias"), ("medicamentos_em_uso", "Medicamentos em uso"),
                ("condicoes_preexistentes", "Condições preexistentes"), ("historico_familiar", "Histórico familiar"),
                ("cirurgias_anteriores", "Cirurgias anteriores"), ("historico_lesoes", "Lesões anteriores"),
                ("exposicoes", "Exposições relevantes"), ("habitos", "Hábitos relevantes"), ("observacoes", "Observações do profissional")]:
                texto_clinico(rotulo, contexto.get(chave))

    if mapa_corporal:
        elementos.append(Paragraph("Mapa corporal", ESTILO_SECAO))

        desenho = _desenhar_mapa_corporal(mapa_corporal)
        if desenho:
            elementos.append(desenho)
            elementos.append(Spacer(1, 6))

        dados_mapa = [["Região", "Vista", "Intensidade", "Tipo", "Horário"]]
        for r in sorted(mapa_corporal, key=lambda x: x.get("intensidade", 0), reverse=True):
            horario = r.get("horario") or ""
            if isinstance(horario, str) and "T" in horario:
                try:
                    horario = datetime.fromisoformat(horario.replace("Z", "+00:00")).strftime("%d/%m/%Y %H:%M")
                except ValueError:
                    pass
            dados_mapa.append([
                r.get("regiao_label", "—"),
                "Frente" if r.get("vista") == "frontal" else "Costas",
                f"{r.get('intensidade', 0)}/10",
                r.get("tipo") or "—",
                horario or "—",
            ])

        tabela_mapa = Table(dados_mapa, colWidths=[5 * cm, 2 * cm, 2.3 * cm, 3.5 * cm, 3.7 * cm], repeatRows=1)
        tabela_mapa.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), COR_PETROLEO),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COR_FUNDO_TABELA]),
            ("GRID", (0, 0), (-1, -1), 0.5, COR_LINHA),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ]))
        elementos.append(tabela_mapa)

        observacoes = [r for r in mapa_corporal if r.get("observacao")]
        if observacoes:
            elementos.append(Spacer(1, 6))
            for r in observacoes:
                elementos.append(Paragraph(
                    f"<b>{r.get('regiao_label')}:</b> {r.get('observacao')}", ESTILO_CORPO,
                ))

    elementos.append(Paragraph("Resultados da avaliação", ESTILO_SECAO))

    if not sintomas and mapa_corporal:
        elementos.append(Paragraph("Mapa corporal registrado sem sintomas confirmados para avaliação.", ESTILO_CORPO))
    elif not sintomas:
        elementos.append(Paragraph('Medidas registradas sem avaliação de sintomas.', ESTILO_CORPO))
    elif not resultados:
        elementos.append(Paragraph(
            "Nenhuma doença na base atingiu o limite mínimo de compatibilidade "
            "com os sintomas selecionados.", ESTILO_CORPO,
        ))
    else:
        dados_tabela = [["Doença", "Compatibilidade", "Severidade", "Tipo"]]
        for r in resultados[:15]:
            dados_tabela.append([
                inicial(r["doenca"]), f"{r['porcentagem']:.1f}%",
                r["severidade"].capitalize(), r["tipo"].capitalize(),
            ])

        tabela = Table(dados_tabela, colWidths=[7.5 * cm, 3.5 * cm, 3.2 * cm, 2.8 * cm], repeatRows=1)
        tabela.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), COR_PETROLEO),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9.5),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COR_FUNDO_TABELA]),
            ("GRID", (0, 0), (-1, -1), 0.5, COR_LINHA),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ]))
        elementos.append(tabela)

        top = resultados[0]
        elementos.append(Paragraph("Hipótese de maior compatibilidade", ESTILO_SECAO))
        elementos.append(Paragraph(
            f"{top['doenca']} — {top['porcentagem']:.1f}% de compatibilidade",
            ESTILO_DESTAQUE_DOENCA,
        ))
        elementos.append(Spacer(1, 6))
        elementos.append(Paragraph(f"<b>Descrição:</b> {top['descricao']}", ESTILO_CORPO))
        elementos.append(Spacer(1, 4))
        elementos.append(Paragraph(f"<b>Referência do catálogo (não é prescrição):</b> {top['tratamento']}", ESTILO_CORPO))
        elementos.append(Spacer(1, 4))
        elementos.append(Paragraph(
            f"<b>Sintomas correspondentes:</b> {', '.join(escape(inicial(s)) for s in top['sintomas_correspondentes'])}",
            ESTILO_CORPO,
        ))

    _rodape_disclaimer(elementos)
    def numerar(canvas, documento):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(COR_TEXTO_SUAVE)
        canvas.drawRightString(A4[0] - 2 * cm, 1 * cm, f"Página {documento.page}")
        canvas.restoreState()
    doc.build(elementos, onFirstPage=numerar, onLaterPages=numerar)
    return buffer.getvalue()


def gerar_pdf_ficha_paciente(paciente, historico: Optional[List[Dict]] = None) -> bytes:
    """Gera o PDF da ficha completa de um paciente, incluindo seu histórico
    recente de diagnósticos, se fornecido."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        topMargin=2 * cm, bottomMargin=2 * cm, leftMargin=2 * cm, rightMargin=2 * cm,
    )
    elementos = []

    idade_txt = getattr(paciente,"idade_texto",None) or ""
    subtitulo = " • ".join(filter(None, [paciente.sexo, idade_txt]))

    _cabecalho(
        elementos,
        f"Ficha do Paciente — {paciente.nome}",
        subtitulo or f"Gerado em {datetime.now().strftime('%d/%m/%Y às %H:%M')}",
    )

    def secao_tabela(titulo: str, campos: List[tuple]):
        elementos.append(Paragraph(titulo, ESTILO_SECAO))
        linhas = [[rotulo, Paragraph(escape(str(valor or "—")).replace("\n", "<br/>"), ESTILO_CORPO)] for rotulo, valor in campos]
        tabela = Table(linhas, colWidths=[5 * cm, 11.5 * cm])
        tabela.setStyle(TableStyle([
            ("FONTSIZE", (0, 0), (-1, -1), 9.5),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("TEXTCOLOR", (0, 0), (0, -1), COR_TEXTO_SUAVE),
            ("TEXTCOLOR", (1, 0), (1, -1), COR_TEXTO),
            ("GRID", (0, 0), (-1, -1), 0.4, COR_LINHA),
            ("BACKGROUND", (0, 0), (0, -1), COR_FUNDO_TABELA),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ]))
        elementos.append(tabela)

    secao_tabela("Dados pessoais", [
        ("CPF", paciente.cpf), ("RG", paciente.rg),
        ("Nascimento", paciente.data_nascimento), ("Estado civil", paciente.estado_civil),
        ("Tipo sanguíneo", paciente.tipo_sanguineo),
    ])

    secao_tabela("Contato", [
        ("Telefone", paciente.telefone), ("Celular", paciente.celular), ("E-mail", paciente.email),
    ])

    endereco = ", ".join(filter(None, [
        paciente.endereco, paciente.numero, paciente.bairro,
        f"{paciente.cidade}/{paciente.estado}" if paciente.cidade else paciente.cidade,
    ])) or None
    secao_tabela("Endereço", [
        ("CEP", paciente.cep), ("Endereço", endereco), ("País", paciente.pais),
    ])

    secao_tabela("Contato de emergência", [
        ("Nome", paciente.contato_emergencia_nome),
        ("Telefone", paciente.contato_emergencia_telefone),
        ("Parentesco", paciente.contato_emergencia_parentesco),
    ])

    if paciente.observacoes:
        elementos.append(Paragraph("Observações", ESTILO_SECAO))
        elementos.append(Paragraph(escape(paciente.observacoes).replace("\n", "<br/>"), ESTILO_CORPO))

    if historico:
        titulo_historico=Paragraph("Histórico recente de diagnósticos", ESTILO_SECAO)
        aviso_historico=ParagraphStyle("AvisoHistoricoFicha",parent=ESTILO_CORPO,keepWithNext=True,spaceAfter=6)
        aviso_historico=Paragraph("Hipóteses não confirmadas; o índice de compatibilidade não estima probabilidade diagnóstica.", aviso_historico)
        dados_hist = [["Data", "Hipótese principal", "Compatibilidade"]]
        for h in historico[:15]:
            data_fmt = h["data_hora"].strftime("%d/%m/%Y %H:%M") if hasattr(h["data_hora"], "strftime") else str(h["data_hora"])
            pct = f"{h['top_porcentagem']:.1f}%" if h.get("top_porcentagem") is not None else "—"
            dados_hist.append([data_fmt, Paragraph(escape(h.get("top_resultado") or "—"), ESTILO_CORPO), pct])

        tabela_hist = Table(dados_hist, colWidths=[4.5 * cm, 8.5 * cm, 3.5 * cm], repeatRows=1)
        tabela_hist.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), COR_PETROLEO),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9.5),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COR_FUNDO_TABELA]),
            ("GRID", (0, 0), (-1, -1), 0.5, COR_LINHA),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ]))
        elementos.append(KeepTogether([titulo_historico,aviso_historico,tabela_hist]))

    elementos.append(Spacer(1, 10))
    status_hex = "#3F7D58" if paciente.ativo else "#5B5648"
    status_txt = "Paciente ativo" if paciente.ativo else "Paciente inativo"
    elementos.append(Paragraph(
        f'<font color="{status_hex}"><b>{status_txt}</b></font>', ESTILO_CORPO,
    ))

    _rodape_disclaimer(elementos)
    def numerar_ficha(canvas, documento):
        canvas.saveState();canvas.setFont("Helvetica",8);canvas.setFillColor(COR_TEXTO_SUAVE)
        if documento.page>1:
            canvas.drawString(2*cm,A4[1]-1*cm,"Sintomar - Ficha do paciente | "+paciente.nome[:75])
        canvas.drawString(2*cm,1*cm,"Sintomar - Documento de demonstração")
        canvas.drawRightString(A4[0]-2*cm,1*cm,f"Página {documento.page}")
        canvas.restoreState()
    doc.build(elementos,onFirstPage=numerar_ficha,onLaterPages=numerar_ficha)
    return buffer.getvalue()


def gerar_pdf_prontuario_longitudinal(paciente_nome: str, registros: list[dict], total: int,
                                     inicio=None, fim=None, incluir_contexto: bool = False) -> bytes:
    """Relatório documental, limitado às avaliações selecionadas e sem inferência."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=1.7*cm, bottomMargin=1.8*cm,
                            leftMargin=1.9*cm, rightMargin=1.9*cm, title="Acompanhamento longitudinal - Sintomar")
    elementos = []
    def stamp(value):
        if value is None:
            return "Sem limite"
        if isinstance(value, str):
            value = datetime.fromisoformat(value.replace("Z", "+00:00"))
        value = value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)
        return value.strftime("%d/%m/%Y %H:%M:%S UTC")
    def plain(value):
        return escape(str(value)).replace("\r\n", "\n").replace("\n", "<br/>")
    def note(label,value):
        elementos.append(Paragraph(f"<b>{label}:</b> {plain(value)}", ESTILO_CORPO))
    def measure(value,unit):
        return "Sem registro" if value is None else f"{value:g}".replace(".",",")+" "+unit
    def list_text(items):
        return ", ".join(inicial(s) for s in (items or [])) or "Sem registro"
    context_labels = {"alergias":"Alergias relatadas", "medicamentos_em_uso":"Medicamentos informados",
                      "condicoes_preexistentes":"Condições preexistentes", "historico_familiar":"Histórico familiar",
                      "cirurgias_anteriores":"Cirurgias anteriores", "historico_lesoes":"Histórico de lesões",
                      "exposicoes":"Exposições relevantes", "habitos":"Hábitos relevantes", "observacoes":"Observações do profissional"}
    _cabecalho(elementos, "Acompanhamento longitudinal - V23 Continuity", "Paciente: " + paciente_nome)
    elementos.append(Paragraph("CONFIDENCIAL - DEMONSTRAÇÃO", ESTILO_SECAO))
    note("Período", f"{stamp(inicio)} até {stamp(fim)} (fim exclusivo, quando informado)")
    note("Abrangência", f"{len(registros)} de {total} avaliações mais recentes no período")
    note("Contexto clínico", "Incluído por solicitação" if incluir_contexto else "Não incluído")
    elementos.append(Spacer(1, 7))
    elementos.append(Paragraph("Documento de registros salvos, sem validação diagnóstica. Campos ausentes não significam normalidade ou negação. A edição local não autentica profissionais. Restrinja o compartilhamento e armazenamento.", ESTILO_CORPO))
    if len(registros)<total:
        elementos.append(Paragraph("A exportação está limitada à quantidade selecionada. Para consultar registros mais antigos, restrinja o período.", ESTILO_CORPO))
    if not registros:
        elementos.append(Paragraph("Nenhuma avaliação registrada no período selecionado.", ESTILO_SECAO))
    for item in registros:
        elementos.append(Paragraph("Avaliação - " + plain(stamp(item["data_hora"])), ESTILO_SECAO))
        note("Identificador de origem", item["id"])
        note("Sintomas presentes", list_text(item.get("sintomas")))
        note("Sintomas explicitamente negados", list_text(item.get("sintomas_negados")))
        note("Regiões marcadas no mapa", item.get("regioes", 0))
        antropometria=item.get("antropometria") or {}
        note("Medidas", " | ".join(f"{label}: {measure(antropometria.get(key),unit)}" for label,key,unit in
                    [("Peso","peso_kg","kg"),("Altura","altura_cm","cm"),("IMC","imc","kg/m²")]))
        note("Temperatura",measure(item.get("temperatura_c"),"°C"))
        glicemia=item.get("glicemia")
        if glicemia:
            note("Glicemia",f"{measure(glicemia.get('valor'),'mg/dL')} | {glicemia.get('contexto') or 'Sem registro'} | {glicemia.get('tipo') or 'Sem registro'}")
            note("Horário da glicemia", stamp(glicemia.get("horario")))
        else:
            note("Glicemia", "Sem registro")
        if incluir_contexto:
            contexto=item.get("contexto") or {}
            elementos.append(Paragraph("Contexto declarado nesta avaliação (não confirma situação atual)", ESTILO_SUBSECAO_CLINICA))
            presentes=[(label,contexto[key]) for key,label in context_labels.items() if isinstance(contexto.get(key),str) and contexto[key].strip()]
            if presentes:
                for label,value in presentes:note(label,value)
            else:
                elementos.append(Paragraph("Sem contexto registrado.", ESTILO_CORPO))
        elementos.append(Spacer(1,8))
        elementos.append(HRFlowable(width="100%", color=COR_LINHA, thickness=.5, spaceAfter=3))
    def numerar(canvas, documento):
        canvas.saveState();canvas.setFont("Helvetica",8);canvas.setFillColor(COR_TEXTO_SUAVE)
        if documento.page>1:
            canvas.drawString(1.9*cm,A4[1]-.8*cm,"Acompanhamento longitudinal | "+paciente_nome[:75])
        canvas.drawString(1.9*cm,.9*cm,"Sintomar V23 - Documento de demonstração")
        canvas.drawRightString(A4[0]-1.9*cm,.9*cm,f"Página {documento.page}")
        canvas.restoreState()
    doc.build(elementos,onFirstPage=numerar,onLaterPages=numerar)
    return buffer.getvalue()
