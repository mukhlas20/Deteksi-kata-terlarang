
import sys
from chat_manager import ChatManager
from config import COLORS

def run_cli_app():
    """Menjalankan aplikasi CLI"""
    chat_manager = ChatManager()
    
    print(f"{COLORS['GREEN']}=== APLIKASI DETEKSI KATA TERLARANG (CLI) ==={COLORS['RESET']}")
    print("Ketik 'exit' untuk keluar")
    print("Ketik 'history' untuk melihat riwayat chat")
    print("Ketik 'clear' untuk menghapus riwayat")
    print("Ketik 'help' untuk bantuan\n")
    
    while True:
        try:
            username = input(f"{COLORS['BLUE']}Username: {COLORS['RESET']}")
            if username.lower() == 'exit':
                break
            
            message = input(f"{COLORS['BLUE']}Pesan  : {COLORS['RESET']}")
            
            if message.lower() == 'exit':
                break
            elif message.lower() == 'history':
                show_history(chat_manager)
                continue
            elif message.lower() == 'clear':
                chat_manager.clear_history()
                print(f"{COLORS['YELLOW']}Riwayat chat telah dihapus{COLORS['RESET']}\n")
                continue
            elif message.lower() == 'help':
                show_help()
                continue
            
            # Proses pesan
            result = chat_manager.add_message(username, message)
            
            # Tampilkan hasil
            print(f"{COLORS['GREEN']}\n=== HASIL ANALISIS ==={COLORS['RESET']}")
            print(f"Pengguna : {username}")
            print(f"Pesan    : {result['highlighted']}")
            print(f"Skor Kesopanan: {result['politeness_score']:.1f}/100")
            
            # Tampilkan rekomendasi jika ada kata terlarang
            forbidden_words = []
            for word_analysis in result['analysis']:
                if word_analysis['forbidden']:
                    forbidden_words.append(word_analysis)
            
            if forbidden_words:
                print(f"{COLORS['YELLOW']}\nKata terlarang ditemukan:{COLORS['RESET']}")
                for word_analysis in forbidden_words:
                    print(f"  - {word_analysis['original']}")
                    print(f"    Alternatif: {', '.join(word_analysis['alternatives'][:3])}")
            
            print()  # Baris kosong untuk pemisah
            
        except KeyboardInterrupt:
            print(f"{COLORS['RED']}\n\nAplikasi dihentikan{COLORS['RESET']}")
            break
        except Exception as e:
            print(f"{COLORS['RED']}Error: {e}{COLORS['RESET']}")
    
    print(f"{COLORS['GREEN']}\nTerima kasih telah menggunakan aplikasi!{COLORS['RESET']}")

def show_history(chat_manager):
    """Menampilkan riwayat chat"""
    history = chat_manager.get_chat_history()
    
    if not history:
        print(f"{COLORS['YELLOW']}Riwayat chat kosong{COLORS['RESET']}\n")
        return
    
    print(f"{COLORS['GREEN']}\n=== RIWAYAT CHAT ==={COLORS['RESET']}")
    for i, chat in enumerate(history, 1):
        print(f"{COLORS['BLUE']}{i}. [{chat['timestamp']}] {chat['username']}:{COLORS['RESET']}")
        print(f"   {chat['highlighted']}")
        print(f"   Skor: {chat['politeness_score']:.1f}/100\n")

def show_help():
    """Menampilkan bantuan"""
    from config import FORBIDDEN_WORDS
    
    print(f"{COLORS['GREEN']}\n=== BANTUAN ==={COLORS['RESET']}")
    print("Perintah:")
    print("  exit    - Keluar dari aplikasi")
    print("  history - Tampilkan riwayat chat")
    print("  clear   - Hapus riwayat chat")
    print("  help    - Tampilkan bantuan ini")
    
    print(f"{COLORS['YELLOW']}\nKata-kata terlarang:{COLORS['RESET']}")
    print(", ".join(FORBIDDEN_WORDS))
    
    print(f"{COLORS['BLUE']}\nAplikasi akan mendeteksi kata terlarang dan memberikan alternatif.{COLORS['RESET']}\n")
