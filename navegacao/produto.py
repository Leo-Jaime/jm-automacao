import time
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# XPaths dos campos do produto
XPATHS = {
    'nome': '//*[@id="nome"]',
    'grupo_id': '//*[@id="fk_p_grupo"]',
    'grupo_nome': '//*[@id="nome_p_grupo"]',
    'categoria_id': '//*[@id="fk_p_categoria"]',
    'categoria_nome': '//*[@id="nome_p_categoria"]',
    'familia_id': '//*[@id="fk_p_familia"]',
    'familia_nome': '//*[@id="nome_p_familia"]',
    'ncm': '//*[@id="ncm"]',
    'salvar': '//*[@id="but"]/a[1]',
}


def ler_produto_atual(driver):
    """Lê todos os campos do produto atualmente aberto."""
    try:
        dados = {}
        for campo, xpath in XPATHS.items():
            if campo == 'salvar':
                continue
            try:
                elem = driver.find_element(By.XPATH, xpath)
                dados[campo] = elem.get_attribute('value') or ''
            except:
                return None
        return dados
    except:
        return None


def preencher_produto(driver, g_id, c_id, f_id):
    """Preenche os campos grupo, categoria e família do produto."""
    def preencher(xpath, valor):
        elem = driver.find_element(By.XPATH, xpath)
        elem.click()
        time.sleep(0.5)
        elem.send_keys(Keys.CONTROL + 'a')
        elem.send_keys(valor)
        elem.send_keys(Keys.TAB)
        time.sleep(1)

    try:
        preencher(XPATHS['grupo_id'], str(g_id))
        preencher(XPATHS['categoria_id'], str(c_id))
        preencher(XPATHS['familia_id'], str(f_id))
        return True
    except Exception as e:
        print(f"❌ Erro ao preencher campos: {e}")
        return False


def salvar_produto(driver):
    """Clica no botão Salvar."""
    try:
        driver.find_element(By.XPATH, XPATHS['salvar']).click()
        time.sleep(2)
        return True
    except:
        return False
