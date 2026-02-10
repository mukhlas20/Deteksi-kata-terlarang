APP_NAME = "Deteksi Kata Terlarang dalam Chat"
APP_VERSION = "2.0.0"
APP_AUTHOR = "Sistem Deteksi Chat v2"
APP_DESCRIPTION = "Aplikasi deteksi kata terlarang menggunakan algoritma KMP dan backtracking"

FORBIDDEN_WORDS = {

    "ringan": [
        "bodoh", "goblok", "tolol", "idiot", "bego", "dungu", "otak udang",
        "kampungan", "kolot", "kuno", "keterlaluan", "sinting", "gila",
        "edan", "stress", "gembel", "miskin", "melarat", "kere"
    ],
    

    "sedang": [
        "anjing", "bangsat", "bajingan", "kampret", "brengsek", "bedebah",
        "bangsat", "kontol", "memek", "ngentot", "jancok", "jembut",
        "pepek", "pantek", "asu", "bajul", "kirik", "pelacur", "lonte",
        "bajingan", "cukong", "preman", "penipu", "koruptor"
    ],
    

    "berat": [
        "kontol", "memek", "ngentot", "jancok", "pepek", "pantek",
        "colmek", "bacot", "bacok", "bangsat", "titit", "toket",
        "goban", "jaban", "kampang", "tempek", "tempik", "kolontong"
    ],
    

    "ras": [
        "cina", "jawa", "sunda", "batak", "madura", "bugis", "melayu",
        "papua", "ambon", "minang", "bali", "dayak", "toraja"
    ],
    
 
    "agama": [
        "kafir", "murtad", "kristen", "islam", "hindu", "buddha",
        "konghucu", "yahudi", "nasrani", "muslim", "hindu", "budha"
    ]
}


SYNONYMS_DICT = {
    "bodoh": ["kurang pintar", "tidak cerdas", "lamban berpikir", "belum paham", 
              "perlu belajar", "sedang berkembang", "masih belajar", 
              "butuh bimbingan", "awam", "pemula", "butuh waktu", "sedang proses",
              "perlu latihan", "belum terbiasa", "perlu pengalaman"],
    
    "goblok": ["kurang cerdas", "belum memahami", "perlu belajar", 
               "masih belajar", "butuh penjelasan", "awam", "pemula",
               "perlu bimbingan", "belum mahir", "sedang proses", "kurang pengalaman",
               "butuh waktu", "perlu contoh", "belum terbiasa"],
    
    "tolol": ["kurang beruntung", "kurang hati-hati", "kurang teliti",
              "tidak sengaja", "kecolongan", "kelalaian", "kesalahan",
              "kekeliruan", "kekurangan", "ketidaktahuan", "kebetulan",
              "kebiasaan", "kealpaan", "keteledoran"],
    
    "idiot": ["berkebutuhan khusus", "spesial", "unik", "berbeda",
              "istimewa", "memiliki kekurangan", "perlu perhatian",
              "butuh dukungan", "berbakat khusus", "luar biasa", "tunanetra",
              "tunarungu", "tunagrahita", "difabel"],
    
    "anjing": ["teman berkaki empat", "hewan peliharaan", "sahabat manusia",
               "binatang setia", "makhluk lucu", "kucing besar", "hewan",
               "binatang", "creature", "fauna", "mamalia", "canine", "doggy"],
    
    "bangsat": ["orang tidak baik", "individu bermasalah", "seseorang",
                "pihak tertentu", "oknum", "pelaku", "tersangka",
                "individu", "sosok", "persona", "figur", "subjek", "objek"],
    
    "kontol": ["organ intim", "bagian tubuh", "anggota badan", 
               "organ reproduksi", "bagian pribadi", "anggota tubuh",
               "organ", "bagian", "anggota", "unsur", "komponen", "elemen"],
    
    "memek": ["organ kewanitaan", "bagian tubuh wanita", "organ reproduksi",
              "bagian pribadi", "anggota tubuh", "organ intim",
              "bagian wanita", "organ", "bagian", "unsur", "komponen"],
    
    "jancok": ["kata kasar", "umpatan", "kata tidak pantas", "makian",
               "kata kotor", "ejekan", "cacian", "hinaan", "umpatan kasar",
               "kata negatif", "kalimat buruk", "perkataan jelek"]
}


ALGORITHM_CONFIG = {
    "kmp_max_pattern_length": 50,
    "backtracking_max_solutions": 15,
    "backtracking_max_depth": 100,
    "case_sensitive": False,
    "enable_fuzzy_matching": True,
    "enable_spell_check": False,
    "min_solution_rating": 3.0
}


UI_CONFIG = {
    "gui_window_size": "1200x800",
    "gui_font_family": "Arial",
    "gui_font_size": 10,
    "gui_theme": "clam",  
    "cli_colors_enabled": True,
    "cli_max_history": 50,
    "cli_prompt": ">> "
}


SYSTEM_MESSAGES = {
    "welcome": "Selamat datang di Aplikasi Deteksi Kata Terlarang!",
    "instruction": "Aplikasi ini menggunakan algoritma KMP dan backtracking untuk mendeteksi kata terlarang.",
    "warning": "PERINGATAN: Pesan mengandung kata terlarang!",
    "clean": "Chat telah dibersihkan. Mulai percakapan baru!",
    "word_added": "Kata telah ditambahkan ke daftar kata terlarang.",
    "word_removed": "Kata telah dihapus dari daftar kata terlarang.",
    "solution_found": "✅ Ditemukan {} solusi alternatif.",
    "no_solution": "⚠ Tidak ditemukan solusi alternatif yang memenuhi syarat."
}


AUTO_RESPONSES = [
    "Pesan Anda telah diterima.",
    "Terima kasih telah mengirim pesan.",
    "Pesan Anda akan diproses.",
    "Sistem sedang memantau percakapan.",
    "Pesan yang baik dan sopan!",
    "Terima kasih telah menjaga percakapan tetap sopan.",
    "Komunikasi yang baik adalah kunci hubungan yang sehat.",
    "Pesan Anda telah tercatat dalam sistem.",
    "Terima kasih atas kontribusi Anda.",
    "Sistem mendeteksi percakapan yang konstruktif."
]


FILE_CONFIG = {
    "default_data_file": "chat_data.json",
    "backup_folder": "backups",
    "export_folder": "exports",
    "log_file": "app_log.txt",
    "max_backup_files": 10,
    "auto_save_interval": 300 
}


if UI_CONFIG["cli_colors_enabled"]:
    try:
        from colorama import init, Fore, Back, Style
        init(autoreset=True)
        
        COLORS = {
            "RED": Fore.RED,
            "GREEN": Fore.GREEN,
            "YELLOW": Fore.YELLOW,
            "BLUE": Fore.BLUE,
            "MAGENTA": Fore.MAGENTA,
            "CYAN": Fore.CYAN,
            "WHITE": Fore.WHITE,
            "RESET": Style.RESET_ALL,
            "BRIGHT": Style.BRIGHT,
            "DIM": Style.DIM
        }
    except ImportError:
        COLORS = {key: "" for key in ["RED", "GREEN", "YELLOW", "BLUE", 
                                      "MAGENTA", "CYAN", "WHITE", "RESET", 
                                      "BRIGHT", "DIM"]}
else:
    COLORS = {key: "" for key in ["RED", "GREEN", "YELLOW", "BLUE", 
                                  "MAGENTA", "CYAN", "WHITE", "RESET", 
                                  "BRIGHT", "DIM"]}

MAX_MESSAGE_LENGTH = 1000
MAX_FORBIDDEN_WORDS = 500
DEFAULT_USER_NAME = "Pengguna"
MAX_SOLUTIONS_DISPLAY = 15
MIN_SOLUTIONS_REQUIRED = 10
SOLUTION_RATING_THRESHOLD = 5.0


def get_all_forbidden_words():
    all_words = []
    for category, words in FORBIDDEN_WORDS.items():
        all_words.extend(words)
    return list(set(all_words)) 

def get_category_for_word(word):
    for category, words in FORBIDDEN_WORDS.items():
        if word in words:
            return category
    return "tidak_terkategori"

def get_synonyms(word):
    return SYNONYMS_DICT.get(word.lower(), [])

def format_time():
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def print_with_color(text, color="WHITE", bold=False):
    """Mencetak teks dengan warna (untuk CLI)"""
    color_code = COLORS.get(color.upper(), "")
    style = COLORS["BRIGHT"] if bold else ""
    reset = COLORS["RESET"]
    print(f"{style}{color_code}{text}{reset}")