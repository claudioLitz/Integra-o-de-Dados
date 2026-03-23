import pyautogui
import time
import threading
import os
from dotenv import load_dotenv


# Função para processar e organizar todos os dados
def processData(FullData):
    # Arrumando Id lote misturado com o ultimo termo
    for i in range(len(FullData)):
        if "Status" in FullData[i]:
            id_lote.append(FullData[i].replace("Status", ""))
            FullData[i] = "Status"

        elif "sucesso" in FullData[i]:
            id_lote.append(FullData[i].replace("sucesso", ""))
            FullData[i] = "sucesso"
            
        elif "processo" in FullData[i]:
            id_lote.append(FullData[i].replace("processo", ""))
            FullData[i] = "processo" 
        else:
            continue

    # Adicionando ao Qtd_produzido
    for i in range(3,len(FullData),2):
        Qtd_produzido.append(FullData[i])
    
    # Adicionando ao Status
    for i in range(4,len(FullData),2):
        Status.append(FullData[i])


# Função em segundo plano para esperar dados
def waitdata():
    FullData = ''
    while True:
        b = input()
        if not b:
            break
        else:
            FullData += b
    FullData = FullData.split('\t')
    processData(FullData)

def preencherforms():
    # Preencher form pela primeira vez (selecionar para )
    pyautogui.press(['tab', 'tab','space','tab'])

    pyautogui.write(f"0{id_lote[0]}", interval=0.1)
    pyautogui.press("tab")
    pyautogui.press("backspace")
    pyautogui.write(f"{Qtd_produzido[0]}", interval=0.1)

    if Status[0] == "sucesso":
        pyautogui.press(['tab', 'space','tab','tab','enter'])

    elif Status[0] == "processo":
        pyautogui.press(['tab', 'tab','space','tab','enter'])

    # Tempo para esperar a pagina seguinte carregar
    time.sleep(2)


    # Continuar preenchendo
    for i in range(1,len(Qtd_produzido)):
        pyautogui.press(['tab', 'tab'])

        pyautogui.write(f"0{id_lote[i]}", interval=0.1)
        pyautogui.press("tab")
        pyautogui.write(f"{Qtd_produzido[i]}", interval=0.1)


        if Status[i] == "sucesso":
            pyautogui.press(['tab', 'space','tab','tab','tab','enter'])

        elif Status[i] == "processo":
            pyautogui.press(['tab','tab','space','tab', 'tab','enter'])

        # Tempo para esperar a pagina seguinte carregar
        time.sleep(2)    



    # Preencher partes especiais
    # Tipo de arquivo
    pyautogui.press(['tab', 'tab'])
    pyautogui.write("remoto")
    pyautogui.press(['tab', 'tab','enter'])


    time.sleep(2)

    # Mandar o arquivo
    pyautogui.press(['tab', 'tab'])
    pyautogui.write("https://github.com/claudioLitz/Integra-o-de-Dados.git")
    pyautogui.press(['tab', 'tab'])

    # Envio final
    # pyautogui.press('enter')


# Creating lists to datas
id_lote = []
Qtd_produzido = []
Status = []

# Load .env
load_dotenv()
email = os.getenv("email_usuario")
senha = os.getenv("senha_usuario")

# Inicia a função waitdata em segundo plano
threading.Thread(target=waitdata).start()


# System will start
pyautogui.alert('System will start') 

# Open excel
pyautogui.press("win")
pyautogui.write('Base_dados', interval=0.1)
pyautogui.press("Enter")

# Wait excel open
time.sleep(2)

# Copy all datas using ctrl + c from excel
pyautogui.moveTo(63, 222)
pyautogui.drag(300, 400, 0.2, button='left')
pyautogui.hotkey('ctrl', 'c')


# Paste data by excel on terminal
pyautogui.hotkey('alt', 'tab')
time.sleep(1)
pyautogui.hotkey('ctrl', "'")
pyautogui.moveTo(952, 687)
pyautogui.dragTo(952, 687, button='right')
pyautogui.press("Enter")
pyautogui.press("Enter")
time.sleep(1)


# Open chrome
pyautogui.press("win")
pyautogui.write('Chrome', interval=0.1)
pyautogui.press("Enter")
time.sleep(1)

# Entra no link do forms e faz o login no google
pyautogui.write('https://forms.gle/SGy2pnLA9LdQfXeSA', interval=0.01)
pyautogui.press("Enter")
time.sleep(4)
pyautogui.write(email, interval=0.01)
pyautogui.press("Enter")
time.sleep(15)
pyautogui.write(senha, interval=0.01)
pyautogui.press("Enter")
time.sleep(15)

preencherforms()
