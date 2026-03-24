import pyautogui
import time
import threading
import os
from dotenv import load_dotenv
from dataclasses import dataclass, field
from typing import List


# -----------------------------------------------------------------------------------
# CONFIGURAÇÕES
# -----------------------------------------------------------------------------------

EXCEL_PATH = r"C:\Users\claudio_litz\Downloads\Base_dados.xlsx"
FORMS_URL  = "https://forms.gle/SGy2pnLA9LdQfXeSA"
GITHUB_URL = "https://github.com/claudioLitz/Integra-o-de-Dados.git"

WAIT_PAGE    = 2   # segundos para página carregar
WAIT_EXCEL   = 2   # segundos para Excel abrir
WAIT_LOGIN   = 15  # segundos para login concluir

KEYWORDS_STATUS = ("Status", "sucesso", "processo")


# -----------------------------------------------------------------------------------
# MODELOS DE DADOS
# -----------------------------------------------------------------------------------

@dataclass
class LoteData:
    id_lote:       List[str] = field(default_factory=list)
    qtd_produzido: List[str] = field(default_factory=list)
    status:        List[str] = field(default_factory=list)


# -----------------------------------------------------------------------------------
# COLETA DE DADOS
# -----------------------------------------------------------------------------------

def coletar_dados_excel():
    """Abre o Excel e copia os dados para a área de transferência."""
    os.startfile(EXCEL_PATH)
    time.sleep(WAIT_EXCEL)
    pyautogui.moveTo(63, 222)
    pyautogui.drag(300, 400, 0.2, button='left')
    pyautogui.hotkey('ctrl', 'c')


def colar_no_terminal():
    """Cola os dados do Excel no terminal via atalhos."""
    pyautogui.hotkey('alt', 'tab')
    time.sleep(1)
    pyautogui.hotkey('ctrl', "'")
    pyautogui.moveTo(952, 687)
    pyautogui.dragTo(952, 687, button='right')
    pyautogui.press("Enter")
    pyautogui.press("Enter")
    time.sleep(1)


def aguardar_entrada_terminal() -> List[str]:
    """Lê linhas do terminal até uma linha vazia e retorna como lista separada por tab."""
    linhas = []
    while True:
        linha = input()
        if not linha:
            break
        linhas.append(linha)
    return "\t".join(linhas).split('\t')


# -----------------------------------------------------------------------------------
# PROCESSAMENTO
# -----------------------------------------------------------------------------------

def separar_keyword(valor: str, lote: LoteData) -> str:
    """
    Se o valor contém uma keyword de status junto com o ID do lote,
    separa os dois e armazena o ID. Retorna apenas a keyword.
    """
    for keyword in KEYWORDS_STATUS:
        if keyword in valor:
            lote.id_lote.append(valor.replace(keyword, ""))
            return keyword
    return valor


def processar_dados(raw: List[str]) -> LoteData:
    """Transforma a lista bruta em um LoteData estruturado."""
    lote = LoteData()

    # Separa IDs que vieram colados com keywords de status
    dados = [separar_keyword(item, lote) for item in raw]

    # Índices pares (a partir de 3) → qtd_produzido
    # Índices ímpares (a partir de 4) → status
    lote.qtd_produzido = dados[3::2]
    lote.status        = dados[4::2]

    return lote


# -----------------------------------------------------------------------------------
# PREENCHIMENTO DO FORMULÁRIO
# -----------------------------------------------------------------------------------

def preencher_primeiro_registro(lote: LoteData):
    """Preenche o primeiro registro do formulário (fluxo ligeiramente diferente)."""
    pyautogui.press(['tab', 'tab', 'space', 'tab'])
    pyautogui.write(f"0{lote.id_lote[0]}", interval=0.1)
    pyautogui.press("tab")
    pyautogui.press("backspace")
    pyautogui.write(lote.qtd_produzido[0], interval=0.1)
    _selecionar_status_primeiro(lote.status[0])
    time.sleep(WAIT_PAGE)


def preencher_registro(id_lote: str, qtd: str, status: str):
    """Preenche um registro subsequente do formulário."""
    pyautogui.press(['tab', 'tab'])
    pyautogui.write(f"0{id_lote}", interval=0.1)
    pyautogui.press("tab")
    pyautogui.write(qtd, interval=0.1)
    _selecionar_status_subsequente(status)
    time.sleep(WAIT_PAGE)


def _selecionar_status_primeiro(status: str):
    if status == "sucesso":
        pyautogui.press(['tab', 'space', 'tab', 'tab', 'enter'])
    elif status == "processo":
        pyautogui.press(['tab', 'tab', 'space', 'tab', 'enter'])


def _selecionar_status_subsequente(status: str):
    if status == "sucesso":
        pyautogui.press(['tab', 'space', 'tab', 'tab', 'tab', 'enter'])
    elif status == "processo":
        pyautogui.press(['tab', 'tab', 'space', 'tab', 'tab', 'enter'])


def preencher_secao_final():
    """Preenche as seções finais do formulário (tipo de arquivo e URL)."""
    # Tipo de arquivo
    pyautogui.press(['tab', 'tab'])
    pyautogui.write("remoto")
    pyautogui.press(['tab', 'tab', 'enter'])
    time.sleep(WAIT_PAGE)

    # URL do repositório
    pyautogui.press(['tab', 'tab'])
    pyautogui.write(GITHUB_URL)
    pyautogui.press(['tab', 'tab'])

    # Envio final (descomente quando pronto)
    # pyautogui.press('enter')


def preencher_formulario(lote: LoteData):
    """Orquestra o preenchimento completo do formulário."""
    preencher_primeiro_registro(lote)

    for i in range(1, len(lote.qtd_produzido)):
        preencher_registro(lote.id_lote[i], lote.qtd_produzido[i], lote.status[i])

    preencher_secao_final()


# -----------------------------------------------------------------------------------
# LOGIN
# -----------------------------------------------------------------------------------

def fazer_login(email: str, senha: str):
    """Abre o Chrome, navega até o Forms e realiza o login."""
    pyautogui.press("win")
    pyautogui.write('Chrome', interval=0.1)
    pyautogui.press("Enter")
    time.sleep(1)

    pyautogui.write(FORMS_URL, interval=0.01)
    pyautogui.press("Enter")
    time.sleep(4)

    pyautogui.write(email, interval=0.01)
    pyautogui.press("Enter")
    time.sleep(WAIT_LOGIN)

    pyautogui.write(senha, interval=0.01)
    pyautogui.press("Enter")
    time.sleep(WAIT_LOGIN)


# -----------------------------------------------------------------------------------
# MAIN
# -----------------------------------------------------------------------------------

def main():
    # Carregar credenciais
    load_dotenv()
    email = os.getenv("email_usuario")
    senha = os.getenv("senha_usuario")

    # Configuração do PyAutoGUI
    pyautogui.FAILSAFE = True

    # Iniciar thread de leitura do terminal
    lote = LoteData()
    raw_dados: List[str] = []

    def _coletar():
        nonlocal raw_dados
        raw_dados = aguardar_entrada_terminal()

    thread = threading.Thread(target=_coletar)
    thread.start()

    pyautogui.alert('System will start')

    # Etapa 1 – Coleta
    coletar_dados_excel()
    colar_no_terminal()

    # Aguarda a thread terminar de ler os dados
    thread.join()

    # Etapa 2 – Processamento
    lote = processar_dados(raw_dados)

    # Etapa 3 – Login e preenchimento
    fazer_login(email, senha)
    preencher_formulario(lote)


if __name__ == "__main__":
    main()