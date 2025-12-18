import os
from time import sleep
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException

# CONFIGURAÇÕES
SITE_URL = "https://equatorialal.gpm.srv.br/index.php"
LOGIN = "renato.costa"
PASSWORD = "Ant00@06@1985"
DOWNLOAD_DIR = r"C:\Users\U1204691\OneDrive - GRUPO EQUATORIAL ENERGIA\Área de Trabalho\GESTÃO EFICIENTE RLUSMC\Exportação GPM\Dezembro"

# Configurar navegador
def configurar_navegador():
    options = Options()
    options.add_argument("--start-maximized")
    options.add_experimental_option('prefs', {
        "download.default_directory": DOWNLOAD_DIR,
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True
    })
    return webdriver.Chrome(service=Service(), options=options)

# Login
def realizar_login(driver):
    driver.get(SITE_URL)
    try:
        WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.ID, "idLogin"))).send_keys(LOGIN)
        driver.find_element(By.ID, "idSenha").send_keys(PASSWORD)
        driver.find_element(By.CSS_SELECTOR, "input[type='submit']").click()
        print("✅ Login realizado com sucesso.")
    except TimeoutException:
        print("❌ Falha ao realizar login. Elementos não encontrados.")
        salvar_html_debug(driver)
        raise

# Navegar no menu
def navegar_menu(driver):
    try:
        WebDriverWait(driver, 20).until(EC.element_to_be_clickable((By.LINK_TEXT, "Serviço"))).click()
        WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.LINK_TEXT, "Turnos"))).click()
        WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//span[text()='Consulta Turno']"))).click()
        print("✅ Navegação no menu concluída com sucesso.")
    except TimeoutException:
        print("❌ Erro ao navegar pelo menu. Elementos não encontrados.")
        salvar_html_debug(driver)
        raise

# Preencher datas e pesquisar
def pesquisar_turnos(driver):
    ontem = (datetime.now() - timedelta(days=1)).strftime("%d/%m/%Y")
    try:
        WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[placeholder='Data Inicial']"))).send_keys(ontem)
        driver.find_element(By.CSS_SELECTOR, "input[placeholder='Data Final']").send_keys(ontem)
        driver.find_element(By.CSS_SELECTOR, "button.btn-primary").click()
        print("✅ Pesquisa realizada com sucesso.")
    except TimeoutException:
        print("❌ Erro ao preencher as datas de pesquisa. Elementos não encontrados.")
        salvar_html_debug(driver)
        raise

# Filtrar coordenadores e baixar arquivos
def baixar_turnos(driver):
    try:
        linhas = WebDriverWait(driver, 20).until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "tr")))
        for linha in linhas:
            try:
                # Verifica coordenador
                coordenador = linha.find_element(By.XPATH, ".//td[@class='coordenador']").text
                if coordenador.strip().lower() == "renato menardi silva costa":
                    codigo = linha.find_element(By.XPATH, ".//td[@class='codigo']/a")
                    codigo.click()

                    # Baixa o PDF
                    WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Gerar PDF')]"))).click()
                    print(f"✅ PDF gerado para o código: {codigo.text}")
                    sleep(5)
                    driver.back()
            except Exception as e:
                print(f"⚠️ Erro ao processar linha: {e}")
                continue
    except TimeoutException:
        print("❌ Erro ao processar turnos para download. Elementos não encontrados.")
        salvar_html_debug(driver)
        raise

# Função para salvar a página HTML ao depurar erros
def salvar_html_debug(driver):
    with open("pagina_debug.html", "w", encoding="utf-8") as f:
        f.write(driver.page_source)
    print("📝 Página HTML salva para depuração: pagina_debug.html")

# Script principal
def main():
    driver = configurar_navegador()
    try:
        realizar_login(driver)
        navegar_menu(driver)
        pesquisar_turnos(driver)
        baixar_turnos(driver)
    finally:
        driver.quit()

if __name__ == "__main__":
    main()