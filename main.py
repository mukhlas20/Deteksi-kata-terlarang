import sys
import argparse
import os

def check_dependencies():
    try:
        import tkinter
        import colorama
        return True
    except ImportError as e:
        print(f"Error: {e}")
        print("\nMenginstal dependencies yang diperlukan...")
        try:
            import subprocess
            subprocess.check_call([sys.executable, "-m", "pip", "install", "colorama"])
            print("Dependencies berhasil diinstal!")
            return True
        except:
            print("Gagal menginstal dependencies.")
            print("Silakan instal manual: pip install colorama")
            return False

def main():
    
    parser = argparse.ArgumentParser(
        description="Aplikasi Deteksi Kata Terlarang dalam Chat",
        epilog="Contoh: python main.py --gui  atau  python main.py --cli"
    )
    
    parser.add_argument(
        "--gui", 
        action="store_true", 
        help="Jalankan versi GUI (Graphical User Interface)"
    )
    
    parser.add_argument(
        "--cli", 
        action="store_true", 
        help="Jalankan versi CLI (Command Line Interface)"
    )
    
    parser.add_argument(
        "--demo", 
        action="store_true", 
        help="Jalankan demo algoritma KMP dan backtracking"
    )
    
    parser.add_argument(
        "--version", 
        action="version", 
        version="Deteksi Kata Terlarang v2.0.0"
    )
    
    args = parser.parse_args()
    
    print("\n" + "="*70)
    print("APLIKASI DETEKSI KATA TERLARANG DALAM CHAT")
    print("="*70)
    print("Menggunakan Algoritma KMP dan Backtracking")
    print("="*70)
    
   
    if not check_dependencies():
        print("Gagal memeriksa dependencies. Aplikasi mungkin tidak berjalan dengan baik.")
    
   
    if not args.gui and not args.cli and not args.demo:
        print("\nPilih mode aplikasi:")
        print("1. GUI (Antarmuka Grafis)")
        print("2. CLI (Command Line Interface)")
        print("3. Demo Algoritma")
        print("4. Keluar")
        
        while True:
            try:
                choice = input("\nPilihan (1-4): ").strip()
                
                if choice == "1":
                    args.gui = True
                    break
                elif choice == "2":
                    args.cli = True
                    break
                elif choice == "3":
                    args.demo = True
                    break
                elif choice == "4":
                    print("\nTerima kasih!")
                    sys.exit(0)
                else:
                    print("Pilihan tidak valid. Silakan pilih 1, 2, 3, atau 4.")
            except KeyboardInterrupt:
                print("\n\nAplikasi dihentikan.")
                sys.exit(0)
    
    
    try:
        if args.gui:
            print("\nMemulai aplikasi GUI...")
            from gui_app import run_gui_app
            run_gui_app()
        
        elif args.cli:
            print("\nMemulai aplikasi CLI...")
            from cli_app import run_cli_app
            run_cli_app()
        
        elif args.demo:
            print("\nMenjalankan demo algoritma...")
            from demo_algorithms import run_demo
            run_demo()
    
    except ImportError as e:
        print(f"\nError: {e}")
        print("\nPastikan semua file sudah tersedia:")
        print("1. kmp_algorithm.py")
        print("2. backtracking_solver.py")
        print("3. chat_manager.py")
        print("4. config.py")
        print("5. gui_app.py / cli_app.py")
        sys.exit(1)
    
    except KeyboardInterrupt:
        print("\n\nAplikasi dihentikan.")
        sys.exit(0)
    
    except Exception as e:
        print(f"\nError tidak terduga: {e}")
        print("\nSilakan coba lagi atau laporkan masalah ini.")
        sys.exit(1)

if __name__ == "__main__":
    main()