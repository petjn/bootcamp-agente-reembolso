"""Arquivo enviado dentro da mensagem (botão de anexo do LangGraph Studio): vira o campo `anexo`, e a mensagem
fica só com o texto. Sem modelo."""

from langchain_core.messages import HumanMessage

from app.agents.reescrita import separar_anexo

PDF = "JVBERi0xLjQK"


def _estado(conteudo):
    return {"mensagens": [HumanMessage(conteudo, id="m1")]}


def test_arquivo_do_studio_vira_anexo():
    estado, anexo = separar_anexo(_estado([
        {"type": "text", "text": ""},
        {"type": "file", "file": {"file_data": f"data:application/pdf;base64,{PDF}", "filename": "recibo.pdf"}}]))
    assert anexo == {"filename": "recibo.pdf", "mime_type": "application/pdf", "base64": PDF}
    assert estado["anexo"] == anexo
    assert estado["mensagens"][-1].content == "" and estado["mensagens"][-1].id == "m1"


def test_imagem_com_texto():
    estado, anexo = separar_anexo(_estado([
        {"type": "text", "text": "segue a foto do recibo"},
        {"type": "image_url", "image_url": {"url": "data:image/png;base64,iVBORw0K"}}]))
    assert anexo["mime_type"] == "image/png" and anexo["base64"] == "iVBORw0K"
    assert estado["mensagens"][-1].content == "segue a foto do recibo"


def test_formato_padrao_do_langchain():
    _, anexo = separar_anexo(_estado([
        {"type": "file", "source_type": "base64", "mime_type": "application/pdf", "data": PDF,
         "metadata": {"filename": "nota.pdf"}}]))
    assert anexo == {"filename": "nota.pdf", "mime_type": "application/pdf", "base64": PDF}


def test_mensagem_de_texto_passa_igual():
    original = _estado("7042 8813 5561 0029")
    estado, anexo = separar_anexo(original)
    assert anexo is None and estado is original


def test_anexo_do_chat_tem_preferencia():
    do_chat = {"filename": "a.pdf", "mime_type": "application/pdf", "base64": "QQ=="}
    estado, anexo = separar_anexo({**_estado([
        {"type": "file", "file": {"file_data": f"data:application/pdf;base64,{PDF}", "filename": "b.pdf"}}]),
        "anexo": do_chat})
    assert anexo is None and estado["anexo"] == do_chat
