import re

COLORS = ["merah", "biru", "hijau", "kuning", "oranye", "ungu", "pink",
          "hitam", "putih", "coklat", "abu"]
SPECIES = ["kelinci", "beruang", "kucing", "anjing", "manusia", "robot",
           "dinosaurus", "burung"]
NUM_MAP = {
    "satu": 1, "dua": 2, "tiga": 3, "empat": 4, "lima": 5,
    "enam": 6, "tujuh": 7, "delapan": 8, "sembilan": 9, "sepuluh": 10,
}

INTENTS = [
    ("NEW_PROJECT", ["buat proyek", "proyek baru", "proyek animasi"]),
    ("CREATE_CHARACTER", ["buat karakter", "tambah karakter", "buat tokoh"]),
    ("SET_CLOTH_COLOR", ["warnai pakaian", "warnai baju", "ganti baju"]),
    ("SET_COLOR", ["warnai", "ubah warna", "beri warna"]),
    ("SET_BACKGROUND", ["buat latar", "ubah latar", "ganti latar", "buat taman", "buat ruangan", "buat langit", "buat pantai"]),
    ("SET_EXPRESSION", ["tersenyum", "senang", "bahagia", "sedih", "menangis", "terkejut", "kaget"]),
    ("ANIMATE", ["berjalan", "berlari", "melompat", "menari", "melambai", "melambaikan"]),
    ("MOVE_CHARACTER", ["geser", "pindahkan", "letakkan"]),
    ("CAMERA", ["kamera", "zoom"]),
    ("SET_DURATION", ["durasi", "adegan selama"]),
    ("SAVE_PROJECT", ["simpan proyek", "simpan"]),
    ("LOAD_PROJECT", ["muat proyek", "buka proyek", "muat"]),
    ("RENDER", ["render video", "ekspor", "export"]),
    ("TIME_OF_DAY", ["suasana", "siang", "malam", "senja"]),
    ("MOVE_BONE", ["gerakkan tangan", "gerakkan kepala", "gerakkan kaki"]),
]


class CommandParser:
    def parse(self, text):
        if not text or not text.strip():
            return {"status": "error", "message": "Perintah kosong.", "intent": None, "entities": {}}
        low = text.lower().strip()
        intent = None
        for name, keywords in INTENTS:
            for kw in keywords:
                if kw in low:
                    intent = name
                    break
            if intent:
                break
        entities = {
            "colors": [c for c in COLORS if re.search(r"\b" + c + r"\b", low)],
            "species": [s for s in SPECIES if re.search(r"\b" + s + r"\b", low)],
            "numbers": re.findall(r"\b\d+(?:\.\d+)?\b", low),
            "names": re.findall(r"bernama\s+([a-zA-Z0-9_]+)", text, re.IGNORECASE),
            "durations": [],
        }
        for word, val in NUM_MAP.items():
            if word + " detik" in low or word + " kali" in low:
                entities["durations"].append(val)
        if intent is None:
            return {"status": "error", "message": "Perintah tidak dikenali.", "intent": None, "entities": entities}
        return {"status": "success", "intent": intent, "entities": entities, "original_text": text}


parser = CommandParser()
