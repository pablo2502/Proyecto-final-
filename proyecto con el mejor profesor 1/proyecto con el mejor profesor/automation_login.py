import os
import time

from selenium.common.exceptions import TimeoutException
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

# Credenciales de ejemplo (de tu BD)
USER = "admin"
PASSWORD = "Admin#2026"

# Tiempos ajustables (o por variables de entorno)
WAIT_SECONDS = int(os.environ.get("AUTOMATION_WAIT_TIMEOUT", "45"))
KEEP_BROWSER_OPEN_SECONDS = int(os.environ.get("AUTOMATION_KEEP_OPEN", "60"))
STEP_PAUSE = float(os.environ.get("AUTOMATION_STEP_PAUSE", "2.5"))
AFTER_PAGE_LOAD = float(os.environ.get("AUTOMATION_AFTER_LOAD", "4"))
AFTER_CLICK = float(os.environ.get("AUTOMATION_AFTER_CLICK", "3"))


def main():
    # CONFIGURACION DE NAVEGADOR
    service = Service(ChromeDriverManager().install())
    option = webdriver.ChromeOptions()
    option.add_argument("--window-size=1920, 1080")

    # Inicia una instancia del navegador Chrome
    driver = webdriver.Chrome(service=service, options=option)

    # Abre la pagina de login de TU proyecto
    driver.get("http://127.0.0.1:5000/login")
    time.sleep(AFTER_PAGE_LOAD)

    # Espera a que cargue la pagina de login
    wait = WebDriverWait(driver, WAIT_SECONDS)
    wait.until(lambda d: d.find_element(By.ID, "user-name"))
    time.sleep(STEP_PAUSE)

    # LOGIN (solo este proceso, siguiendo el codigo de referencia)
    driver.find_element(By.ID, "user-name").send_keys(USER)
    time.sleep(STEP_PAUSE)
    driver.find_element(By.ID, "password").send_keys(PASSWORD)
    time.sleep(STEP_PAUSE)
    driver.find_element(By.ID, "login-button").click()
    time.sleep(AFTER_CLICK)

    # Espera para que cargue la pagina despues del login
    # En la interfaz, el header muestra el link a /logout.
    try:
        wait.until(lambda d: d.find_element(By.XPATH, "//*[@href='/logout']")).is_displayed()
    except TimeoutException:
        # Si no aparece /logout por algun motivo, al menos espera un poco
        time.sleep(5)

    time.sleep(STEP_PAUSE)

    # Mantener el navegador abierto para que veas la interfaz
    time.sleep(KEEP_BROWSER_OPEN_SECONDS)

    # Cierra el navegador
    driver.quit()


if __name__ == "__main__":
    main()

