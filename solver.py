import math
from collections import Counter


def tr_upper(text: str) -> str:
    return text.replace("i", "İ").replace("ı", "I").upper()


def load_words(filepath: str) -> list[str]:
    words = []
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            w = tr_upper(line.strip())
            if len(w) == 5 and w.isalpha():
                words.append(w)
    # Tekrar edenleri temizle, sırayı koru
    return list(dict.fromkeys(words))


def get_feedback(guess: str, target: str) -> str:
    """Tahmin ile hedef kelime arasındaki renk çıktısını (G/Y/B) hesaplar."""
    result = ["B"] * 5
    target_chars = list(target)

    # Önce tam eşleşmeleri (Yeşil - G) işaretle
    for i in range(5):
        if guess[i] == target[i]:
            result[i] = "G"
            target_chars[i] = None

    # Sonra yeri yanlış olanları (Sarı - Y) işaretle
    for i in range(5):
        if result[i] == "B" and guess[i] in target_chars:
            result[i] = "Y"
            target_chars[target_chars.index(guess[i])] = None

    return "".join(result)


def filter_words(candidates: list[str], guess: str, feedback: str) -> list[str]:
    """Verilen geri bildirime uyan aday kelimeleri tutar."""
    return [w for w in candidates if get_feedback(guess, w) == feedback]


def calculate_entropy(guess: str, candidates: list[str]) -> float:
    """Bir tahminin aday havuzunu ortalama kaç bit bilgiyle böldüğünü hesaplar."""
    total = len(candidates)
    pattern_counts = Counter(get_feedback(guess, target) for target in candidates)

    entropy = 0.0
    for count in pattern_counts.values():
        p = count / total
        entropy -= p * math.log2(p)
    return entropy


def pick_best_word(candidates: list[str], all_words: list[str] | None = None) -> str:
    """Entropi hesabı ile en çok bilgi veren kelimeyi seçer."""
    if not candidates:
        return ""
    if len(candidates) <= 2:
        return candidates[0]

    # Performans için aday sayısı çok fazlaysa önce sadece adaylar arasından en iyisini seç
    # Aday sayısı 150'nin altındaysa daha fazla bilgi almak için tüm sözlükten de eleme kelimesi dene
    search_pool = candidates if len(candidates) > 150 or not all_words else all_words

    best_word = candidates[0]
    best_score = -1.0

    for guess in search_pool:
        score = calculate_entropy(guess, candidates)
        # Eşit entropide doğrudan cevabın kendisi olabilecek (candidates içindeki) kelimeye küçük avantaj ver
        if guess in candidates:
            score += 0.001

        if score > best_score:
            best_score = score
            best_word = guess

    return best_word