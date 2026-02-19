import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options


def iniciar_navegador(url_login):
    """Inicia o Chrome e navega para a página de login."""
    options = Options()
    options.add_experimental_option("detach", True)
    options.add_argument("--disable-notifications")
    options.add_argument("--start-maximized")

    print("🚀 Iniciando navegador...")
    driver = webdriver.Chrome(options=options)
    driver.get(url_login)
    return driver


def fazer_login(driver, pin, senha):
    """Faz login automático no sistema."""
    wait = WebDriverWait(driver, 30)
    print("🔐 Fazendo login...")

    try:
        wait.until(EC.presence_of_element_located((By.ID, "frm-login")))
        time.sleep(2)

        inputs = driver.find_elements(By.CSS_SELECTOR, "#frm-login input")
        campos_texto = [i for i in inputs if i.get_attribute('type') in ('text', 'tel', 'number', '')]
        campos_senha = [i for i in inputs if i.get_attribute('type') == 'password']

        if campos_texto:
            campos_texto[0].clear()
            campos_texto[0].send_keys(pin)
        if campos_senha:
            campos_senha[0].clear()
            campos_senha[0].send_keys(senha)

        botoes = driver.find_elements(By.CSS_SELECTOR,
            "#frm-login button[type='submit'], #frm-login input[type='submit'], "
            "#frm-login button, #frm-login .btn"
        )
        if botoes:
            botoes[0].click()
        else:
            if campos_senha:
                campos_senha[0].send_keys(Keys.RETURN)

        wait.until(EC.invisibility_of_element_located((By.ID, "frm-login")))
        print("✅ Login OK!")
        return True

    except Exception as e:
        print(f"❌ Erro no login: {e}")
        input("   Faça login manualmente e tecle ENTER...")
        return True


def navegar_para_lista(driver, url_lista, delay_carregamento=8):
    """Navega para a tela de lista de produtos."""
    print("📋 Abrindo lista de produtos...")
    driver.get(url_lista)
    time.sleep(delay_carregamento)

    # Tenta entrar no iframe se existir
    try:
        WebDriverWait(driver, 5).until(
            EC.frame_to_be_available_and_switch_to_it((By.ID, "21em_iframe"))
        )
    except:
        pass
    print("✅ Tela de lista carregada.")


def pesquisar_produto(driver, nome_produto, delay_seguro=2):
    """
    Pesquisa um produto pelo nome na tela de lista.
    1. Clica no ícone de pesquisar
    2. Digita o nome no filtro
    3. Clica em filtrar
    4. Clica no primeiro resultado
    Retorna True se encontrou e abriu o produto.
    """
    wait = WebDriverWait(driver, 15)

    try:
        # 1. Clicar no ícone de pesquisar
        xpath_pesquisar = '//*[@id="tabelaIco"]/div[3]/img'
        try:
            btn_pesq = wait.until(EC.element_to_be_clickable((By.XPATH, xpath_pesquisar)))
            btn_pesq.click()
        except:
            elem = driver.find_element(By.XPATH, xpath_pesquisar)
            driver.execute_script("arguments[0].click();", elem)

        time.sleep(delay_seguro)

        # 2. Digitar o nome no campo de filtro
        xpath_filtro = '//*[@id="filtro"]'
        campo_filtro = wait.until(EC.presence_of_element_located((By.XPATH, xpath_filtro)))
        campo_filtro.clear()
        campo_filtro.send_keys(nome_produto)
        time.sleep(0.5)

        # 3. Clicar em filtrar
        xpath_filtrar = '//*[@id="botaoF"]/input'
        try:
            btn_filtrar = wait.until(EC.element_to_be_clickable((By.XPATH, xpath_filtrar)))
            btn_filtrar.click()
        except:
            elem = driver.find_element(By.XPATH, xpath_filtrar)
            driver.execute_script("arguments[0].click();", elem)

        time.sleep(delay_seguro)

        # 4. Clicar no primeiro resultado da tabela
        xpath_primeiro = '//*[@id="itens"]/table/tbody/tr[3]/td[4]'
        try:
            btn_prod = wait.until(EC.element_to_be_clickable((By.XPATH, xpath_primeiro)))
            btn_prod.click()
        except:
            try:
                elem = driver.find_element(By.XPATH, xpath_primeiro)
                driver.execute_script("arguments[0].click();", elem)
            except:
                print(f"  ⚠️ Produto não encontrado na pesquisa: {nome_produto[:40]}")
                return False

        # Volta ao contexto principal (sai do iframe se estiver)
        driver.switch_to.default_content()
        time.sleep(3)
        return True

    except Exception as e:
        print(f"  ❌ Erro na pesquisa: {e}")
        return False


def voltar_para_lista(driver, url_lista, delay_carregamento=5):
    """Volta para a tela de lista de produtos (para pesquisar o próximo)."""
    driver.get(url_lista)
    time.sleep(delay_carregamento)

    # Tenta entrar no iframe se existir
    try:
        WebDriverWait(driver, 5).until(
            EC.frame_to_be_available_and_switch_to_it((By.ID, "21em_iframe"))
        )
    except:
        pass
