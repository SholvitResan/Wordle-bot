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


def tr_upper(text: str) -> str:
    return text.replace("ı", "I").replace("i", "İ").upper()


def type_word_on_keyboard(driver, word: str):
    """Kelimeyi sitedeki sanal klavye butonlarının textContent değerleriyle eşleştirip tıklar."""
    target_word = word if word.isupper() else tr_upper(word)

    buttons = driver.find_elements(By.TAG_NAME, "button")
    key_map = {}
    enter_btn = None

    for btn in buttons:
        raw_txt = (btn.get_attribute("textContent") or btn.text or "").strip()
        if len(raw_txt) == 1:
            # Hem orijinal hâlini hem de Türkçe büyük hâlini haritaya ekle
            key_map[raw_txt] = btn
            if raw_txt == "i":
                key_map["İ"] = btn
            elif raw_txt == "ı":
                key_map["I"] = btn
            else:
                key_map[tr_upper(raw_txt)] = btn
        elif raw_txt.lower() in ("gönder", "gır", "gir", "enter"):
            enter_btn = btn

    for letter in target_word:
        if letter in key_map:
            key_map[letter].click()
            time.sleep(0.06)
        else:
            # Ne olur ne olmaz buton bulunamazsa küçük harf eşleşmesini dene
            print(f"[UYARI] Klavyede '{letter}' butonu bulunamadi!")

    time.sleep(0.1)
    if enter_btn:
        enter_btn.click()
    else:
        ActionChains(driver).send_keys(Keys.ENTER).perform()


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
    actions = ActionChains(driver)
    for _ in range(5):
        actions.send_keys(Keys.BACKSPACE)
    actions.perform()
    time.sleep(0.2)


def start_next_game(driver):
    time.sleep(1.5)
    try:
        next_btn = driver.find_element(
            By.XPATH,
            "//button[contains(translate(normalize-space(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZİI', 'abcdefghijklmnopqrstuvwxyziı'), 'yeni') "
            "or contains(translate(normalize-space(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZİI', 'abcdefghijklmnopqrstuvwxyziı'), 'tekrar') "
            "or contains(translate(normalize-space(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'play again') "
            "or contains(translate(normalize-space(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'new game')]"
        )
        next_btn.click()
        time.sleep(1.0)
    except Exception:
        driver.refresh()
        WebDriverWait(driver, 15).until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, 'div[role="grid"]'))
        )
        time.sleep(1.5)
        try:
            driver.find_element(By.CSS_SELECTOR, 'div[role="grid"]').click()
        except Exception:
            ActionChains(driver).send_keys(Keys.ESCAPE).perform()
        time.sleep(0.5)


def play_one_game(driver, all_words: list[str]):
    candidates = all_words.copy()

    for step in range(6):
        while True:
            if not candidates:
                print("Aday kelime kalmadi.")
                return

            guess = "KALEM" if step == 0 and "KALEM" in candidates else pick_best_word(candidates)
            print(f"[{step + 1}. Tahmin] -> {guess}")

            type_word_on_keyboard(driver, guess)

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

    game_count = 1
    try:
        while True:
            print(f"\n--- {game_count}. Oyun Basliyor ---")
            play_one_game(driver, words)
            game_count += 1
            start_next_game(driver)
    except KeyboardInterrupt:
        print("\nBot durduruldu.")
    finally:
        driver.quit()