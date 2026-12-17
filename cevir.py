import json

with open("5-harfliler.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# Eger liste ise dogrudan al, sozluk ise anahtarlarini/degerlerini al
words = data if isinstance(data, list) else list(data.keys())

temiz = []
for w in words:
    kelime = str(w).strip().replace("i", "İ").replace("ı", "I").upper()
    if len(kelime) == 5:
        temiz.append(kelime)

# Tekrar edenleri temizle ve sirala
temiz = sorted(set(temiz))

with open("kelimeler.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(temiz))

print(f"Tamamlandi! Toplam {len(temiz)} kelime kelimeler.txt dosyasina yazildi.")