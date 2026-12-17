from collections import Counter


def tr_upper(text: str) -> str:
    return text.replace("i", "İ").replace("ı", "I").upper()


def load_words(path: str = "kelimeler.txt") -> list[str]:
    with open(path, "r", encoding="utf-8") as f:
        words = [tr_upper(line.strip()) for line in f if line.strip()]
    return [w for w in words if len(w) == 5]


def get_feedback(guess: str, target: str) -> str:
    """Bir tahminin hedef kelimeye gore G/Y/B sonucunu uretir."""
    result = ["B"] * 5
    remaining = Counter(target)

    # Once yesiller
    for i in range(5):
        if guess[i] == target[i]:
            result[i] = "G"
            remaining[guess[i]] -= 1

    # Sonra sarilar
    for i in range(5):
        if result[i] == "B" and remaining[guess[i]] > 0:
            result[i] = "Y"
            remaining[guess[i]] -= 1

    return "".join(result)


def filter_words(words: list[str], guess: str, feedback: str) -> list[str]:
    """Verilen tahmin ve G/Y/B sonucuna uyan kelimeleri tutar."""
    return [w for w in words if get_feedback(guess, w) == feedback]


def pick_best_word(words: list[str]) -> str:
    """Kalan adaylar icinde farkli harf frekansi en yuksek kelimeyi secer."""
    if not words:
        raise ValueError("Aday kelime kalmadi.")
    if len(words) <= 2:
        return words[0]

    freq = Counter(ch for w in words for ch in set(w))
    return max(words, key=lambda w: sum(freq[ch] for ch in set(w)))


if __name__ == "__main__":
    candidates = load_words()
    print(f"Yuklenen kelime sayisi: {len(candidates)}")

    for step in range(1, 7):
        guess = "KALEM" if step == 1 and "KALEM" in candidates else pick_best_word(candidates)
        print(f"\n[{step}. Tahmin] -> {guess}")
        fb = input("Sonucu gir (ornek: BYGBB - G:yesil, Y:sari, B:gri): ").strip().upper()

        if fb == "GGGGG":
            print(f"Bulundu: {guess} ({step} hamlede)")
            break

        candidates = filter_words(candidates, guess, fb)
        print(f"Kalan aday sayisi: {len(candidates)}")