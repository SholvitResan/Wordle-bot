import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

from solver import load_words, filter_words, pick_best_word


def read_row_feedback(driver, row_index: int) -> str:
    rows = driver.find_elements(By.CSS_SELECTOR, 'div[role="row"]')
    if row_index >= len(rows):
        return ""

    tiles = rows[row_index].find_elements(By.CSS_SELECTOR, 'div[role="gridcell"]')
    feedback = []

    for tile in tiles:
        classes = (tile.get_attribute("class") or "").split()
        if "correct" in classes:
            feedback.append("G")
        elif "semicorrect" in classes:
            feedback.append("Y")
        elif "incorrect" in classes:
            feedback.append("B")
        else:
            return ""

    return "".join(feedback)


def clear_current_row(driver):
    """Satirdaki 5 harfi siler."""
    actions = ActionChains(driver)
    for _ in range(5):
        actions.send_keys(Keys.BACKSPACE)
    actions.perform()
    time.sleep(0.2)


def play_one_game(driver, all_words: list[str]):
    candidates = all_words.copy()

    for step in range(6):
        while True:
            if not candidates:
                print("Aday kelime kalmadi.")
                return

            guess = "KALEM" if step == 0 and "KALEM" in candidates else pick_best_word(candidates)
            print(f"[{step + 1}. Tahmin] -> {guess}")

            ActionChains(driver).send_keys(guess.lower()).send_keys(Keys.ENTER).perform()

            fb = ""
            for _ in range(10):
                time.sleep(0.3)
                fb = read_row_feedback(driver, step)
                if len(fb) == 5:
                    break

            if len(fb) == 5:
                break

            print(f" -> '{guess}' gecersiz kelime, silinip yenisi deneniyor...")
            candidates.remove(guess)
            clear_current_row(driver)

        print(f"Gelen sonuc -> {fb}")

        if fb == "GGGGG":
            print(f"Bulundu! {guess} ({step + 1} hamlede)")
            return

        candidates = filter_words(candidates, guess, fb)
        print(f"Kalan aday sayisi: {len(candidates)}")


if __name__ == "__main__":
    words = load_words("kelimeler.txt")
    print(f"Yuklenen kelime sayisi: {len(words)}")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    driver.get("https://wordle.global/tr/unlimited")

    grid = WebDriverWait(driver, 15).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, 'div[role="grid"]'))
    )
    time.sleep(1.5)
    try:
        grid.click()
    except Exception:
        ActionChains(driver).send_keys(Keys.ESCAPE).perform()
    time.sleep(0.5)

    play_one_game(driver, words)

    input("\nKapatmak icin Enter'a bas...")
    driver.quit()