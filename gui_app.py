import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import time
from datetime import datetime
from chat_manager import ChatManager, WordManager
from kmp_algorithm import KMPAlgorithm
from backtracking_solver import BacktrackingSolver
from config import APP_NAME, APP_VERSION, SYSTEM_MESSAGES, UI_CONFIG

class ChatGUI:
    
    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_NAME} v{APP_VERSION}")
        self.root.geometry(UI_CONFIG["gui_window_size"])
        
       
        self.chat_manager = ChatManager()
        self.kmp = KMPAlgorithm()
        self.backtracking_solver = BacktrackingSolver()
        
        
        self.current_user = "Pengguna"
        self.auto_response = True
        self.case_sensitive = False
        self.show_visualization = True
        
       
        self.current_solutions = []
        self.selected_solution = None
        
       
        self.setup_ui()
        
       
        self.load_data()
        
        
        self.add_system_message(SYSTEM_MESSAGES["welcome"])
        self.add_system_message(SYSTEM_MESSAGES["instruction"])
    
    def setup_ui(self):
        style = ttk.Style()
        style.theme_use(UI_CONFIG["gui_theme"])
        
       
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.setup_chat_tab()
        self.setup_solutions_tab()              
        self.setup_word_management_tab() 
        self.setup_statistics_tab()
        self.setup_algorithm_tab()
        self.setup_settings_tab()
        self.setup_status_bar()
        self.setup_menu_bar()
    
    def setup_chat_tab(self):
        chat_frame = ttk.Frame(self.notebook)
        self.notebook.add(chat_frame, text="💬 Chat")
        left_panel = ttk.Frame(chat_frame)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        chat_container = ttk.Frame(left_panel)
        chat_container.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.chat_display = scrolledtext.ScrolledText(
            chat_container,
            wrap=tk.WORD,
            font=(UI_CONFIG["gui_font_family"], UI_CONFIG["gui_font_size"]),
            bg="#f9f9f9",
            relief=tk.SUNKEN,
            borderwidth=2
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True)
        self.chat_display.config(state='disabled')
        self.chat_display.tag_config("system", foreground="gray")
        self.chat_display.tag_config("user", foreground="blue", font=(UI_CONFIG["gui_font_family"], UI_CONFIG["gui_font_size"], "bold"))
        self.chat_display.tag_config("warning", foreground="red")
        self.chat_display.tag_config("highlight", background="yellow", font=(UI_CONFIG["gui_font_family"], UI_CONFIG["gui_font_size"], "bold"))
        input_frame = ttk.Frame(left_panel)
        input_frame.pack(fill=tk.X)
        input_label = ttk.Label(input_frame, text="Ketik pesan Anda:", font=(UI_CONFIG["gui_font_family"], 10, "bold"))
        input_label.pack(anchor=tk.W, pady=(0, 5))
        self.message_input = scrolledtext.ScrolledText(
            input_frame,
            wrap=tk.WORD,
            height=4,
            font=(UI_CONFIG["gui_font_family"], UI_CONFIG["gui_font_size"]),
            relief=tk.SUNKEN,
            borderwidth=1
        )
        self.message_input.pack(fill=tk.X, pady=(0, 10))
        self.message_input.bind("<Return>", self.on_enter_pressed)
        self.message_input.bind("<Control-Return>", lambda e: self.message_input.insert(tk.END, "\n"))

        button_frame = ttk.Frame(left_panel)
        button_frame.pack(fill=tk.X)

        buttons = [
            ("📤 Kirim Pesan", self.send_message, "#4CAF50"),
            ("🗑️ Bersihkan Chat", self.clear_chat, "#f44336"),
            ("🧪 Pesan Uji", self.add_test_message, "#2196F3"),
            ("📊 Statistik", self.show_quick_stats, "#9C27B0")
        ]
        
        for text, command, color in buttons:
            btn = tk.Button(
                button_frame,
                text=text,
                command=command,
                bg=color,
                fg="white",
                font=(UI_CONFIG["gui_font_family"], 9),
                relief=tk.RAISED,
                borderwidth=2
            )
            btn.pack(side=tk.LEFT, padx=(0, 10))

        right_panel = ttk.Frame(chat_frame, width=250)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y)
        right_panel.pack_propagate(False)

        user_frame = ttk.LabelFrame(right_panel, text="Pengguna", padding=10)
        user_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(user_frame, text="Nama:").pack(anchor=tk.W)
        self.user_name_var = tk.StringVar(value=self.current_user)
        user_entry = ttk.Entry(user_frame, textvariable=self.user_name_var)
        user_entry.pack(fill=tk.X, pady=(0, 10))
        
        change_btn = ttk.Button(user_frame, text="Ganti Nama", command=self.change_user_name)
        change_btn.pack()

        stats_frame = ttk.LabelFrame(right_panel, text="Statistik Cepat", padding=10)
        stats_frame.pack(fill=tk.X)
        
        self.quick_stats_labels = {}
        stats_data = [
            ("Total Pesan", "total_messages"),
            ("Kata Terlarang", "total_forbidden_detected"),
            ("Peringatan", "total_warnings")
        ]
        
        for label_text, key in stats_data:
            frame = ttk.Frame(stats_frame)
            frame.pack(fill=tk.X, pady=(0, 5))
            
            ttk.Label(frame, text=f"{label_text}:").pack(side=tk.LEFT)
            value_label = ttk.Label(frame, text="0", font=(UI_CONFIG["gui_font_family"], 9, "bold"))
            value_label.pack(side=tk.RIGHT)
            
            self.quick_stats_labels[key] = value_label

        self.update_quick_stats()
    
    def setup_solutions_tab(self):
        """Setup tab solusi alternatif"""
        solutions_frame = ttk.Frame(self.notebook)
        self.notebook.add(solutions_frame, text="🚀 Solusi Alternatif")

        header_frame = ttk.Frame(solutions_frame)
        header_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(
            header_frame,
            text="SOLUSI ALTERNATIF (Backtracking)",
            font=(UI_CONFIG["gui_font_family"], 14, "bold")
        ).pack(side=tk.LEFT)

        self.solutions_info = ttk.Label(header_frame, text="Tidak ada kata terlarang terdeteksi")
        self.solutions_info.pack(side=tk.RIGHT)

        main_container = ttk.Frame(solutions_frame)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        left_panel = ttk.Frame(main_container)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        columns = ("ID", "Rating", "Solusi")
        self.solutions_tree = ttk.Treeview(
            left_panel,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        for col in columns:
            self.solutions_tree.heading(col, text=col)
        
        self.solutions_tree.column("ID", width=50, anchor=tk.CENTER)
        self.solutions_tree.column("Rating", width=70, anchor=tk.CENTER)
        self.solutions_tree.column("Solusi", width=400)
        
        self.solutions_tree.pack(fill=tk.BOTH, expand=True)
        tree_scroll = ttk.Scrollbar(
            left_panel,
            orient=tk.VERTICAL,
            command=self.solutions_tree.yview
        )
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.solutions_tree.configure(yscrollcommand=tree_scroll.set)

        self.solutions_tree.bind("<<TreeviewSelect>>", self.on_solution_selected)

        right_panel = ttk.Frame(main_container, width=300)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y)
        right_panel.pack_propagate(False)

        detail_frame = ttk.LabelFrame(right_panel, text="Detail Solusi", padding=10)
        detail_frame.pack(fill=tk.BOTH, expand=True)

        self.solution_detail = scrolledtext.ScrolledText(
            detail_frame,
            wrap=tk.WORD,
            height=15,
            font=(UI_CONFIG["gui_font_family"], UI_CONFIG["gui_font_size"] - 1),
            state='disabled'
        )
        self.solution_detail.pack(fill=tk.BOTH, expand=True)

        button_frame = ttk.Frame(detail_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))

        use_btn = ttk.Button(
            button_frame,
            text="Gunakan Solusi Ini",
            command=self.use_selected_solution,
            state='disabled'
        )
        use_btn.pack(side=tk.LEFT, padx=(0, 5))
        self.use_solution_btn = use_btn
        
        copy_btn = ttk.Button(
            button_frame,
            text="Salin ke Clipboard",
            command=self.copy_solution_to_clipboard
        )
        copy_btn.pack(side=tk.LEFT)
        
        bottom_frame = ttk.LabelFrame(right_panel, text="Pesan Asli", padding=10)
        bottom_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.original_message_label = ttk.Label(
            bottom_frame,
            text="",
            wraplength=280,
            justify=tk.LEFT
        )
        self.original_message_label.pack(fill=tk.X)
    
    def setup_word_management_tab(self):
        word_frame = ttk.Frame(self.notebook)
        self.notebook.add(word_frame, text="📝 Kata Terlarang")

        left_panel = ttk.Frame(word_frame)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        list_frame = ttk.LabelFrame(left_panel, text="Daftar Kata Terlarang", padding=10)
        list_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("Kata", "Kategori", "Terdeteksi")
        self.words_tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show="headings",
            selectmode="extended"
        )
        
        for col in columns:
            self.words_tree.heading(col, text=col)
            self.words_tree.column(col, width=150)
        
        self.words_tree.pack(fill=tk.BOTH, expand=True)

        words_scroll = ttk.Scrollbar(
            list_frame,
            orient=tk.VERTICAL,
            command=self.words_tree.yview
        )
        words_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.words_tree.configure(yscrollcommand=words_scroll.set)
        

        self.update_word_list()
        

        right_panel = ttk.Frame(word_frame, width=300)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y)
        right_panel.pack_propagate(False)
        

        add_frame = ttk.LabelFrame(right_panel, text="Tambah Kata Baru", padding=10)
        add_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(add_frame, text="Kata:").pack(anchor=tk.W)
        self.new_word_entry = ttk.Entry(add_frame)
        self.new_word_entry.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(add_frame, text="Kategori:").pack(anchor=tk.W)
        self.category_var = tk.StringVar(value="ringan")
        category_combo = ttk.Combobox(
            add_frame,
            textvariable=self.category_var,
            values=["ringan", "sedang", "berat", "ras", "agama"],
            state="readonly"
        )
        category_combo.pack(fill=tk.X, pady=(0, 10))
        
        add_btn = ttk.Button(add_frame, text="Tambah Kata", command=self.add_new_word)
        add_btn.pack()
        

        delete_frame = ttk.LabelFrame(right_panel, text="Hapus Kata", padding=10)
        delete_frame.pack(fill=tk.X, pady=(0, 10))
        
        delete_btn = ttk.Button(
            delete_frame,
            text="Hapus Kata Terpilih",
            command=self.delete_selected_words,
            style="Danger.TButton"
        )
        delete_btn.pack()

        io_frame = ttk.LabelFrame(right_panel, text="Impor/Ekspor", padding=10)
        io_frame.pack(fill=tk.X)
        
        ttk.Button(
            io_frame,
            text="Impor dari File",
            command=self.import_words_from_file
        ).pack(fill=tk.X, pady=(0, 5))
        
        ttk.Button(
            io_frame,
            text="Ekspor ke File",
            command=self.export_words_to_file
        ).pack(fill=tk.X)

        style = ttk.Style()
        style.configure("Danger.TButton", foreground="white", background="#f44336")
    
    def setup_statistics_tab(self):
        stats_frame = ttk.Frame(self.notebook)
        self.notebook.add(stats_frame, text="📊 Statistik")
        

        stats_notebook = ttk.Notebook(stats_frame)
        stats_notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        

        general_frame = ttk.Frame(stats_notebook)
        stats_notebook.add(general_frame, text="Umum")
        

        cards_frame = ttk.Frame(general_frame)
        cards_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.stats_cards = {}
        stats_data = [
            ("Total Pesan", "total_messages", "#4CAF50"),
            ("Kata Terlarang", "total_forbidden_detected", "#f44336"),
            ("Peringatan", "total_warnings", "#FF9800"),
            ("Waktu Deteksi", "avg_detection_time_ms", "#2196F3")
        ]
        
        for i, (title, key, color) in enumerate(stats_data):
            card = tk.Frame(
                cards_frame,
                bg=color,
                relief=tk.RAISED,
                borderwidth=2
            )
            card.grid(row=0, column=i, padx=5, pady=5, sticky="nsew")
            
            cards_frame.grid_columnconfigure(i, weight=1)
            

            title_label = tk.Label(
                card,
                text=title,
                bg=color,
                fg="white",
                font=(UI_CONFIG["gui_font_family"], 10, "bold")
            )
            title_label.pack(pady=(10, 5))
            

            value_label = tk.Label(
                card,
                text="0",
                bg=color,
                fg="white",
                font=(UI_CONFIG["gui_font_family"], 16, "bold")
            )
            value_label.pack(pady=(0, 10))
            
            self.stats_cards[key] = value_label
        

        detail_frame = ttk.LabelFrame(general_frame, text="Detail Statistik", padding=10)
        detail_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        

        self.stats_detail = scrolledtext.ScrolledText(
            detail_frame,
            wrap=tk.WORD,
            font=(UI_CONFIG["gui_font_family"], UI_CONFIG["gui_font_size"]),
            state='disabled'
        )
        self.stats_detail.pack(fill=tk.BOTH, expand=True)
        

        users_frame = ttk.Frame(stats_notebook)
        stats_notebook.add(users_frame, text="Pengguna")

        user_columns = ("Pengguna", "Total Pesan", "Kata Terlarang", "Persentase")
        self.users_tree = ttk.Treeview(
            users_frame,
            columns=user_columns,
            show="headings"
        )
        
        for col in user_columns:
            self.users_tree.heading(col, text=col)
            self.users_tree.column(col, width=150)
        
        self.users_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        

        words_frame = ttk.Frame(stats_notebook)
        stats_notebook.add(words_frame, text="Frekuensi Kata")
        

        word_freq_columns = ("Kata", "Kategori", "Frekuensi", "Terakhir")
        self.word_freq_tree = ttk.Treeview(
            words_frame,
            columns=word_freq_columns,
            show="headings"
        )
        
        for col in word_freq_columns:
            self.word_freq_tree.heading(col, text=col)
            self.word_freq_tree.column(col, width=120)
        
        self.word_freq_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        

        self.update_statistics_display()
    
    def setup_algorithm_tab(self):

        algo_frame = ttk.Frame(self.notebook)
        self.notebook.add(algo_frame, text="🔍 Algoritma")
        

        control_frame = ttk.Frame(algo_frame)
        control_frame.pack(fill=tk.X, padx=10, pady=10)
        

        input_frame = ttk.Frame(control_frame)
        input_frame.pack(fill=tk.X)
        
        ttk.Label(input_frame, text="Teks:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.algo_text_entry = ttk.Entry(input_frame, width=50)
        self.algo_text_entry.grid(row=0, column=1, sticky=tk.W+tk.E, padx=(5, 0), pady=5)
        self.algo_text_entry.insert(0, "Ini adalah contoh kalimat yang mengandung kata contoh.")
        
        ttk.Label(input_frame, text="Pola:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.algo_pattern_entry = ttk.Entry(input_frame, width=50)
        self.algo_pattern_entry.grid(row=1, column=1, sticky=tk.W+tk.E, padx=(5, 0), pady=5)
        self.algo_pattern_entry.insert(0, "contoh")
        
        input_frame.grid_columnconfigure(1, weight=1)
        
 
        options_frame = ttk.Frame(control_frame)
        options_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.algo_case_var = tk.BooleanVar(value=False)
        case_check = ttk.Checkbutton(
            options_frame,
            text="Case Sensitive",
            variable=self.algo_case_var
        )
        case_check.pack(side=tk.LEFT, padx=(0, 10))

        button_frame = ttk.Frame(control_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(
            button_frame,
            text="Visualisasi KMP",
            command=self.visualize_kmp
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(
            button_frame,
            text="Bandingkan dengan Naif",
            command=self.compare_algorithms
        ).pack(side=tk.LEFT)

        output_frame = ttk.LabelFrame(algo_frame, text="Output", padding=10)
        output_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        self.algo_output = scrolledtext.ScrolledText(
            output_frame,
            wrap=tk.WORD,
            font=("Courier New", 9),
            state='disabled'
        )
        self.algo_output.pack(fill=tk.BOTH, expand=True)
    
    def setup_settings_tab(self):
        """Setup tab pengaturan"""
        settings_frame = ttk.Frame(self.notebook)
        self.notebook.add(settings_frame, text="⚙️ Pengaturan")

        left_panel = ttk.Frame(settings_frame)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        general_frame = ttk.LabelFrame(left_panel, text="Pengaturan Umum", padding=10)
        general_frame.pack(fill=tk.X, pady=(0, 10))

        self.auto_response_var = tk.BooleanVar(value=self.auto_response)
        auto_response_check = ttk.Checkbutton(
            general_frame,
            text="Aktifkan Respon Otomatis",
            variable=self.auto_response_var,
            command=self.toggle_auto_response
        )
        auto_response_check.pack(anchor=tk.W, pady=(0, 5))

        self.case_sensitive_var = tk.BooleanVar(value=self.case_sensitive)
        case_sensitive_check = ttk.Checkbutton(
            general_frame,
            text="Deteksi Case Sensitive",
            variable=self.case_sensitive_var
        )
        case_sensitive_check.pack(anchor=tk.W, pady=(0, 5))

        self.show_viz_var = tk.BooleanVar(value=self.show_visualization)
        show_viz_check = ttk.Checkbutton(
            general_frame,
            text="Tampilkan Visualisasi Algoritma",
            variable=self.show_viz_var,
            command=self.toggle_visualization
        )
        show_viz_check.pack(anchor=tk.W, pady=(0, 5))

        length_frame = ttk.Frame(general_frame)
        length_frame.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(length_frame, text="Panjang Maksimal Pesan:").pack(side=tk.LEFT)
        self.max_length_var = tk.StringVar(value="1000")
        length_spin = ttk.Spinbox(
            length_frame,
            from_=100,
            to=5000,
            textvariable=self.max_length_var,
            width=10
        )
        length_spin.pack(side=tk.RIGHT)

        right_panel = ttk.Frame(settings_frame, width=250)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y)
        right_panel.pack_propagate(False)

        backup_frame = ttk.LabelFrame(right_panel, text="Backup & Restore", padding=10)
        backup_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(
            backup_frame,
            text="Simpan Data Chat",
            command=self.save_chat_data
        ).pack(fill=tk.X, pady=(0, 5))
        
        ttk.Button(
            backup_frame,
            text="Muat Data Chat",
            command=self.load_chat_data
        ).pack(fill=tk.X, pady=(0, 5))
        
        ttk.Button(
            backup_frame,
            text="Ekspor Laporan",
            command=self.export_report
        ).pack(fill=tk.X)

        reset_frame = ttk.LabelFrame(right_panel, text="Reset", padding=10)
        reset_frame.pack(fill=tk.X)
        
        ttk.Button(
            reset_frame,
            text="Reset Aplikasi",
            command=self.reset_application,
            style="Danger.TButton"
        ).pack(fill=tk.X)
    
    def setup_status_bar(self):
        self.status_bar = ttk.Label(
            self.root,
            text="Siap",
            relief=tk.SUNKEN,
            anchor=tk.W
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def setup_menu_bar(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Simpan Chat", command=self.save_chat_data)
        file_menu.add_command(label="Muat Chat", command=self.load_chat_data)
        file_menu.add_separator()
        file_menu.add_command(label="Ekspor Laporan", command=self.export_report)
        file_menu.add_separator()
        file_menu.add_command(label="Keluar", command=self.root.quit)
 
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Bersihkan Chat", command=self.clear_chat)
        tools_menu.add_command(label="Statistik", command=lambda: self.notebook.select(3))
        tools_menu.add_separator()
        tools_menu.add_command(label="Kelola Kata Terlarang", command=lambda: self.notebook.select(2))

        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="Tentang", command=self.show_about)
        help_menu.add_command(label="Bantuan", command=self.show_help)
    
    
    def send_message(self):
        message = self.message_input.get("1.0", tk.END).strip()
        
        if not message:
            messagebox.showwarning("Peringatan", "Pesan tidak boleh kosong!")
            return
        

        try:
            max_len = int(self.max_length_var.get())
            if len(message) > max_len:
                messagebox.showwarning(
                    "Peringatan", 
                    f"Pesan terlalu panjang! Maksimal {max_len} karakter."
                )
                return
        except ValueError:
            pass
        

        message_obj, detection_result = self.chat_manager.add_message(
            self.current_user, 
            message,
            self.case_sensitive_var.get()
        )
        

        self.display_message(message_obj, detection_result)
        self.message_input.delete("1.0", tk.END)
        self.update_quick_stats()
        self.update_status(f"Pesan dikirim. Waktu deteksi: {detection_result['detection_time_ms']:.2f} ms")
        if detection_result["detected"]:
            self.show_backtracking_solutions(message_obj, detection_result)
            self.notebook.select(1)  
        else:
            self.clear_solutions_display()
        
        if self.auto_response and not detection_result["detected"]:
            self.auto_respond()
    
    def display_message(self, message_obj, detection_result):
        self.chat_display.config(state='normal')
        time_str = message_obj.timestamp.strftime("%H:%M:%S")
        if message_obj.sender == "SISTEM":
            self.chat_display.insert(tk.END, f"[{time_str}] {message_obj.sender}: {message_obj.content}\n", "system")
        else:
            self.chat_display.insert(tk.END, f"[{time_str}] {message_obj.sender}: {message_obj.content}\n", "user")
        if detection_result["detected"]:
            warning_msg = f"   ⚠ {SYSTEM_MESSAGES['warning']} ({detection_result['total_occurrences']} kata terlarang)\n"
            self.chat_display.insert(tk.END, warning_msg, "warning")
        
        self.chat_display.config(state='disabled')
        self.chat_display.see(tk.END)
    
    def show_backtracking_solutions(self, message_obj, detection_result):
        self.solutions_info.config(
            text=f"Ditemukan {len(message_obj.alternatives)} solusi alternatif"
        )
        self.original_message_label.config(text=message_obj.content)
        self.current_solutions = message_obj.alternatives
        for item in self.solutions_tree.get_children():
            self.solutions_tree.delete(item)
        
        for solution in message_obj.alternatives:
            solution_text = solution["solution"]
            display_text = solution_text[:80] + "..." if len(solution_text) > 80 else solution_text
            
            self.solutions_tree.insert(
                "",
                tk.END,
                values=(
                    solution["id"],
                    f"{solution['rating']}/10",
                    display_text
                ),
                tags=("solution",)
            )
        
        if message_obj.alternatives:
            self.show_solution_detail(message_obj.alternatives[0])
            self.use_solution_btn.config(state='normal')
        
        self.update_status(f"Ditemukan {len(message_obj.alternatives)} solusi alternatif")
    
    def show_solution_detail(self, solution):
        """Menampilkan detail solusi"""
        self.solution_detail.config(state='normal')
        self.solution_detail.delete("1.0", tk.END)
        

        self.solution_detail.insert(tk.END, f"SOLUSI #{solution['id']}\n", "title")
        self.solution_detail.insert(tk.END, "="*50 + "\n\n")
        
        self.solution_detail.insert(tk.END, "RATING: ", "label")
        self.solution_detail.insert(tk.END, f"{solution['rating']}/10\n\n", "rating")
        
        self.solution_detail.insert(tk.END, "SOLUSI:\n", "label")
        self.solution_detail.insert(tk.END, f"{solution['solution']}\n\n", "normal")
        
        self.solution_detail.insert(tk.END, "PENJELASAN:\n", "label")
        self.solution_detail.insert(tk.END, f"{solution['explanation']}\n", "normal")
        

        self.solution_detail.tag_config("title", font=(UI_CONFIG["gui_font_family"], 11, "bold"))
        self.solution_detail.tag_config("label", font=(UI_CONFIG["gui_font_family"], 10, "bold"))
        self.solution_detail.tag_config("rating", foreground="blue")
        self.solution_detail.tag_config("normal", foreground="black")
        
        self.solution_detail.config(state='disabled')
        

        self.selected_solution = solution
    
    def on_solution_selected(self, event):
        selection = self.solutions_tree.selection()
        if not selection:
            return
        
        item = self.solutions_tree.item(selection[0])
        solution_id = int(item["values"][0])
        

        for solution in self.current_solutions:
            if solution["id"] == solution_id:
                self.show_solution_detail(solution)
                break
    
    def use_selected_solution(self):
       
        if not self.selected_solution:
            messagebox.showwarning("Peringatan", "Pilih solusi terlebih dahulu!")
            return
        

        self.message_input.delete("1.0", tk.END)
        self.message_input.insert("1.0", self.selected_solution["solution"])
        

        self.update_status(f"Menggunakan solusi #{self.selected_solution['id']}")
        

        self.notebook.select(0)
    
    def copy_solution_to_clipboard(self):
        if not self.selected_solution:
            messagebox.showwarning("Peringatan", "Tidak ada solusi yang dipilih!")
            return
        
        self.root.clipboard_clear()
        self.root.clipboard_append(self.selected_solution["solution"])
        self.update_status("Solusi disalin ke clipboard")
    
    def clear_solutions_display(self):
        for item in self.solutions_tree.get_children():
            self.solutions_tree.delete(item)
        
        self.solution_detail.config(state='normal')
        self.solution_detail.delete("1.0", tk.END)
        self.solution_detail.config(state='disabled')
        
        self.original_message_label.config(text="")
        self.solutions_info.config(text="Tidak ada kata terlarang terdeteksi")
        self.use_solution_btn.config(state='disabled')
        self.current_solutions = []
        self.selected_solution = None
    
    def add_test_message(self):
        test_messages = [
            "Dasar kamu bodoh sekali!",
            "Kerjaannya cuma bikin masalah, dasar goblok!",
            "Anjing banget sih lu, nggak bisa dipercaya",
            "Dasar tolol, perintah sederhana aja nggak bisa",
            "Ini adalah percakapan yang baik dan sopan.",
            "Terima kasih atas bantuannya, kamu sangat membantu.",
            "Aku suka belajar algoritma KMP untuk pencarian string.",
            "Kontol itu kata yang sangat tidak pantas untuk diucapkan."
        ]
        
        import random
        test_message = random.choice(test_messages)
        
        self.message_input.delete("1.0", tk.END)
        self.message_input.insert("1.0", test_message)
    
    def clear_chat(self):
        """Membersihkan chat"""
        if messagebox.askyesno("Konfirmasi", "Apakah Anda yakin ingin membersihkan chat?"):
            self.chat_manager.clear_chat()
            self.chat_display.config(state='normal')
            self.chat_display.delete("1.0", tk.END)
            self.chat_display.config(state='disabled')
            
            self.add_system_message(SYSTEM_MESSAGES["clean"])
            self.update_quick_stats()
            self.update_statistics_display()
            self.update_status("Chat telah dibersihkan")
    
    def change_user_name(self):
        """Mengganti nama pengguna"""
        new_name = self.user_name_var.get().strip()
        
        if new_name and new_name != self.current_user:
            old_name = self.current_user
            self.current_user = new_name
            
            self.add_system_message(f"Pengguna '{old_name}' berganti nama menjadi '{new_name}'")
            self.update_status(f"Nama pengguna: {new_name}")
    
    def add_system_message(self, message):
        """Menambahkan pesan sistem"""
        self.chat_display.config(state='normal')
        self.chat_display.insert(tk.END, f"[SISTEM]: {message}\n", "system")
        self.chat_display.config(state='disabled')
        self.chat_display.see(tk.END)
    
    def update_quick_stats(self):
        """Memperbarui statistik cepat"""
        stats = self.chat_manager.get_statistics()
        
        self.quick_stats_labels["total_messages"].config(text=str(stats["total_messages"]))
        self.quick_stats_labels["total_forbidden_detected"].config(text=str(stats["total_forbidden_detected"]))
        self.quick_stats_labels["total_warnings"].config(text=str(stats["total_warnings"]))
    
    def update_statistics_display(self):
        """Memperbarui tampilan statistik"""
        stats = self.chat_manager.get_statistics()
        
        for key, label in self.stats_cards.items():
            if key == "avg_detection_time_ms":
                label.config(text=f"{stats.get(key, 0):.2f} ms")
            else:
                label.config(text=str(stats.get(key, 0)))
        
        self.stats_detail.config(state='normal')
        self.stats_detail.delete("1.0", tk.END)
        
        detail_text = f"""STATISTIK DETEKSI KATA TERLARANG
{"="*50}

PERFORMA:
  Total pesan: {stats['total_messages']}
  Pesan dengan kata terlarang: {stats['total_warnings']}
  Total kata terlarang ditemukan: {stats['total_forbidden_detected']}
  Persentase bermasalah: {stats.get('forbidden_percentage', 0):.1f}%
  Waktu deteksi rata-rata: {stats.get('avg_detection_time_ms', 0):.2f} ms
  Durasi sesi: {stats.get('session_duration', '0:00:00')}

STATISTIK KATA:
"""
        
        word_stats = stats.get('word_statistics', {})
        detail_text += f"  Total kata terlarang: {word_stats.get('total_words', 0)}\n"
        detail_text += f"  Total deteksi: {word_stats.get('total_detections', 0)}\n\n"
        
        detail_text += "  Kategori:\n"
        for category, count in word_stats.get('category_counts', {}).items():
            detail_text += f"    {category}: {count} deteksi\n"
        
        detail_text += "\n  Kata paling sering:\n"
        for word, count in word_stats.get('top_words', [])[:5]:
            detail_text += f"    {word}: {count} kali\n"
        
        self.stats_detail.insert(tk.END, detail_text)
        self.stats_detail.config(state='disabled')
        
        for item in self.users_tree.get_children():
            self.users_tree.delete(item)
        
        user_stats = stats.get('users', {})
        for user, data in user_stats.items():
            total = data.get('message_count', 0)
            forbidden = data.get('forbidden_count', 0)
            percentage = (forbidden / total * 100) if total > 0 else 0
            
            self.users_tree.insert(
                "",
                tk.END,
                values=(user, total, forbidden, f"{percentage:.1f}%")
            )
        
        for item in self.word_freq_tree.get_children():
            self.word_freq_tree.delete(item)
        
        word_manager = self.chat_manager.word_manager
        for word, word_data in word_manager.word_stats.items():
            category = word_data.get('category', 'tidak_terkategori')
            count = word_data.get('detected_count', 0)
            last_detected = word_data.get('last_detected', '')
            
            if last_detected:
                try:
                    last_time = datetime.fromisoformat(last_detected)
                    last_str = last_time.strftime("%H:%M:%S")
                except:
                    last_str = last_detected
            else:
                last_str = "-"
            
            self.word_freq_tree.insert(
                "",
                tk.END,
                values=(word, category, count, last_str)
            )
    
    def update_word_list(self):
        for item in self.words_tree.get_children():
            self.words_tree.delete(item)
        
        word_manager = self.chat_manager.word_manager
        
        for category in word_manager.get_categories():
            words = word_manager.get_words_by_category(category)
            for word in words:
                stats = word_manager.word_stats.get(word, {})
                detected_count = stats.get('detected_count', 0)
                
                self.words_tree.insert(
                    "",
                    tk.END,
                    values=(word, category, detected_count)
                )
    
    def add_new_word(self):
        word = self.new_word_entry.get().strip()
        category = self.category_var.get()
        
        if not word:
            messagebox.showwarning("Peringatan", "Masukkan kata terlebih dahulu!")
            return
        
        if self.chat_manager.word_manager.add_word(word, category):
            self.update_word_list()
            self.new_word_entry.delete(0, tk.END)
            self.add_system_message(f"Kata '{word}' ditambahkan ke kategori '{category}'")
            self.update_status(f"Kata ditambahkan: {word}")
        else:
            messagebox.showinfo("Info", f"Kata '{word}' sudah ada dalam daftar.")
    
    def delete_selected_words(self):
        selections = self.words_tree.selection()
        
        if not selections:
            messagebox.showwarning("Peringatan", "Pilih kata yang akan dihapus!")
            return
        
        if not messagebox.askyesno("Konfirmasi", f"Hapus {len(selections)} kata terpilih?"):
            return
        
        deleted_words = []
        for item in selections:
            values = self.words_tree.item(item, "values")
            if values:
                word = values[0]
                if self.chat_manager.word_manager.remove_word(word):
                    deleted_words.append(word)
        
        self.update_word_list()
        
        if deleted_words:
            self.add_system_message(f"{len(deleted_words)} kata dihapus dari daftar")
            self.update_status(f"Kata dihapus: {', '.join(deleted_words[:3])}{'...' if len(deleted_words) > 3 else ''}")
    
    def import_words_from_file(self):
        filename = filedialog.askopenfilename(
            title="Pilih file kata terlarang",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            if self.chat_manager.word_manager.load_from_file(filename):
                self.update_word_list()
                messagebox.showinfo("Sukses", f"Kata berhasil diimpor dari {filename}")
                self.update_status(f"Kata diimpor dari: {filename}")
            else:
                messagebox.showerror("Error", "Gagal mengimpor kata dari file")
    
    def export_words_to_file(self):
        filename = filedialog.asksaveasfilename(
            title="Simpan daftar kata terlarang",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            if self.chat_manager.word_manager.save_to_file(filename):
                messagebox.showinfo("Sukses", f"Kata berhasil diekspor ke {filename}")
                self.update_status(f"Kata diekspor ke: {filename}")
            else:
                messagebox.showerror("Error", "Gagal mengekspor kata ke file")
    
    def visualize_kmp(self):
        text = self.algo_text_entry.get()
        pattern = self.algo_pattern_entry.get()
        case_sensitive = self.algo_case_var.get()
        
        if not text or not pattern:
            messagebox.showwarning("Peringatan", "Masukkan teks dan pola terlebih dahulu!")
            return

        steps = self.kmp.visualize_search_process(text, pattern, case_sensitive)
        

        self.algo_output.config(state='normal')
        self.algo_output.delete("1.0", tk.END)
        
        for step in steps:
            self.algo_output.insert(tk.END, step + "\n")
        
        self.algo_output.config(state='disabled')
        self.algo_output.see("1.0")
        
        self.update_status(f"Visualisasi KMP: '{pattern}' dalam '{text[:30]}...'")
    
    def compare_algorithms(self):
        text = self.algo_text_entry.get()
        pattern = self.algo_pattern_entry.get()
        case_sensitive = self.algo_case_var.get()
        
        if not text or not pattern:
            messagebox.showwarning("Peringatan", "Masukkan teks dan pola terlebih dahulu!")
            return
        
        # Bandingkan
        comparison = self.kmp.compare_with_naive_search(text, pattern, case_sensitive)
        
        # Tampilkan hasil
        self.algo_output.config(state='normal')
        self.algo_output.delete("1.0", tk.END)
        
        result_text = f"""PERBANDINGAN ALGORITMA
{"="*50}

Pola: '{comparison['pattern']}'
Teks panjang: {comparison['text_length']}
Pola panjang: {comparison['pattern_length']}

ALGORITMA KMP:
  Kemunculan: {comparison['kmp']['occurrences']}
  Posisi: {comparison['kmp']['positions']}
  Waktu: {comparison['kmp']['time_ms']:.4f} ms

ALGORITMA NAIF:
  Kemunculan: {comparison['naive']['occurrences']}
  Posisi: {comparison['naive']['positions']}
  Waktu: {comparison['naive']['time_ms']:.4f} ms

PERBANDINGAN:
  KMP {comparison['improvement']:.2f}x lebih cepat dari Naif
"""
        
        self.algo_output.insert(tk.END, result_text)
        self.algo_output.config(state='disabled')
        self.algo_output.see("1.0")
        
        self.update_status(f"Perbandingan: KMP {comparison['improvement']:.1f}x lebih cepat")
    
    def toggle_auto_response(self):
        self.auto_response = self.auto_response_var.get()
        status = "diaktifkan" if self.auto_response else "dinonaktifkan"
        self.update_status(f"Respon otomatis {status}")
    
    def toggle_visualization(self):
        self.show_visualization = self.show_viz_var.get()
        status = "diaktifkan" if self.show_visualization else "dinonaktifkan"
        self.update_status(f"Visualisasi algoritma {status}")
    
    def auto_respond(self):
        response = self.chat_manager.get_auto_response()
        
        def delayed_response():
            time.sleep(1)
            
            response_obj, _ = self.chat_manager.add_message("SISTEM", response)
            
            self.root.after(0, lambda: self.add_system_message(response))
            self.root.after(0, self.update_quick_stats)
        
        thread = threading.Thread(target=delayed_response, daemon=True)
        thread.start()
    
    def save_chat_data(self):
        filename = filedialog.asksaveasfilename(
            title="Simpan data chat",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            if self.chat_manager.save_chat_history(filename):
                messagebox.showinfo("Sukses", f"Data chat berhasil disimpan ke {filename}")
                self.update_status(f"Data disimpan: {filename}")
            else:
                messagebox.showerror("Error", "Gagal menyimpan data chat")
    
    def load_chat_data(self):
        filename = filedialog.askopenfilename(
            title="Pilih file data chat",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            if self.chat_manager.load_chat_history(filename):
                self.update_word_list()
                self.update_statistics_display()
                self.update_quick_stats()
                

                self.chat_display.config(state='normal')
                self.chat_display.delete("1.0", tk.END)
                
                messages = self.chat_manager.get_messages(limit=50)
                for msg in messages:
                    time_str = msg.timestamp.strftime("%H:%M:%S")
                    if msg.sender == "SISTEM":
                        self.chat_display.insert(tk.END, f"[{time_str}] {msg.sender}: {msg.content}\n", "system")
                    else:
                        self.chat_display.insert(tk.END, f"[{time_str}] {msg.sender}: {msg.content}\n", "user")
                
                self.chat_display.config(state='disabled')
                self.chat_display.see(tk.END)
                
                messagebox.showinfo("Sukses", f"Data chat berhasil dimuat dari {filename}")
                self.update_status(f"Data dimuat: {filename}")
            else:
                messagebox.showerror("Error", "Gagal memuat data chat")
    
    def export_report(self):
        filename = filedialog.asksaveasfilename(
            title="Simpan laporan",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if filename:
            if filename.endswith(".txt"):
                format_type = "txt"
            else:
                format_type = "json"
            
            if self.chat_manager.export_report(filename, format_type):
                messagebox.showinfo("Sukses", f"Laporan berhasil diekspor ke {filename}")
                self.update_status(f"Laporan diekspor: {filename}")
            else:
                messagebox.showerror("Error", "Gagal mengekspor laporan")
    
    def reset_application(self):
        if messagebox.askyesno("Konfirmasi", 
                              "Apakah Anda yakin ingin mereset aplikasi?\nSemua data yang tidak disimpan akan hilang."):
            

            self.chat_manager.clear_chat()

            self.chat_display.config(state='normal')
            self.chat_display.delete("1.0", tk.END)
            self.chat_display.config(state='disabled')
            
            self.clear_solutions_display()
            self.update_word_list()
            self.update_statistics_display()
            self.update_quick_stats()
            

            self.current_user = "Pengguna"
            self.user_name_var.set(self.current_user)
            self.auto_response = True
            self.auto_response_var.set(True)
            self.case_sensitive = False
            self.case_sensitive_var.set(False)
            

            self.add_system_message("Aplikasi telah direset ke keadaan awal.")
            self.update_status("Aplikasi direset")
    
    def load_data(self):

        import os
        
        if os.path.exists("chat_data.json"):
            try:
                self.chat_manager.load_chat_history("chat_data.json")
                self.update_status("Data dimuat dari file")
            except:
                pass
    
    def update_status(self, message):

        self.status_bar.config(text=message)
    
    def on_enter_pressed(self, event):
        if not event.state & 0x1: 
            self.send_message()
            return "break"
        return None
    
    def show_about(self):
        about_text = f"""{APP_NAME} v{APP_VERSION}

Aplikasi deteksi kata terlarang dalam percakapan chat
menggunakan algoritma KMP (Knuth-Morris-Pratt) dan
backtracking untuk solusi alternatif.

Fitur:
• Deteksi kata terlarang dengan algoritma KMP
• 10+ solusi alternatif dengan backtracking
• Statistik dan laporan lengkap
• Visualisasi algoritma
• Kelola daftar kata terlarang

Dikembangkan untuk tujuan edukasi dan penelitian.
"""
        
        messagebox.showinfo("Tentang Aplikasi", about_text)
    
    def show_help(self):
        """Menampilkan bantuan"""
        help_text = """PANDUAN PENGGUNAAN

1. KIRIM PESAN:
   • Ketik pesan di text area
   • Tekan Enter atau klik "Kirim Pesan"
   • Shift+Enter untuk baris baru

2. SOLUSI ALTERNATIF:
   • Ketika pesan mengandung kata terlarang, 
     sistem akan menampilkan solusi alternatif
   • Pilih solusi untuk melihat detail
   • Gunakan "Gunakan Solusi Ini" untuk mengganti pesan

3. KELOLA KATA TERLARANG:
   • Tambah/hapus kata terlarang di tab "Kata Terlarang"
   • Kelompokkan kata berdasarkan kategori
   • Impor/ekspor daftar kata

4. STATISTIK:
   • Lihat statistik deteksi di tab "Statistik"
   • Ekspor laporan untuk analisis lebih lanjut

5. VISUALISASI ALGORITMA:
   • Lihat cara kerja algoritma KMP
   • Bandingkan dengan algoritma naif

6. PENGATURAN:
   • Aktifkan/nonaktifkan fitur
   • Simpan/muat data chat
   • Reset aplikasi jika diperlukan
"""
        
        messagebox.showinfo("Bantuan", help_text)
    
    def show_quick_stats(self):
        """Menampilkan statistik cepat"""
        stats = self.chat_manager.get_statistics()
        
        quick_stats = f"""STATISTIK CEPAT

Total Pesan: {stats['total_messages']}
Pesan dengan Kata Terlarang: {stats['total_warnings']}
Total Kata Terlarang Ditemukan: {stats['total_forbidden_detected']}
Persentase Bermasalah: {stats.get('forbidden_percentage', 0):.1f}%
Waktu Deteksi Rata-rata: {stats.get('avg_detection_time_ms', 0):.2f} ms

Pengguna Aktif: {len(stats.get('users', {}))}
"""
        
        messagebox.showinfo("Statistik Cepat", quick_stats)

def run_gui_app():
    root = tk.Tk()
    
    try:
        root.iconbitmap("icon.ico")
    except:
        pass
    
    app = ChatGUI(root)
    
  
    def on_closing():

        try:
            app.chat_manager.save_chat_history("chat_data.json")
        except:
            pass
        root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    

    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'+{x}+{y}')
    
    root.mainloop()

if __name__ == "__main__":
    run_gui_app()