import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.patches import Rectangle
import matplotlib.patches as mpatches
import json
import os
from datetime import datetime
from dataclasses import dataclass, asdict
from typing import List, Dict
import random

# ============================================================================
# СТИЛЬ ПРОГРАМИ (ТЕМНА ТЕМА З БОРДОВИМ)
# ============================================================================

class DarkTheme:
    """Темна тема з бордовими акцентами"""
    
    COLORS = {
        'bg_dark': '#0A0A0A',
        'bg_medium': '#1A1A1A',
        'bg_light': '#2A2A2A',
        'text_white': '#FFFFFF',
        'text_gray': '#CCCCCC',
        'text_dark': '#888888',
        'accent_bordeaux': '#8B0000',
        'accent_dark_bordeaux': '#600000',
        'accent_light_bordeaux': '#A52A2A',
        'accent_gold': '#FFD700',
        'border': '#333333',
        'success': '#00AA00',
        'warning': '#FFAA00',
        'error': '#FF4444',
        'highlight': '#4A0000',
        'grid_line': '#444444'
    }
    
    @staticmethod
    def apply_theme(root):
        """Застосування темної теми до всіх віджетів"""
        style = ttk.Style()
        
        # Налаштування стилів
        style.theme_create('dark_theme', parent='alt', settings={
            'TLabel': {
                'configure': {
                    'background': DarkTheme.COLORS['bg_dark'],
                    'foreground': DarkTheme.COLORS['text_white'],
                    'font': ('Segoe UI', 10)
                }
            },
            'TButton': {
                'configure': {
                    'background': DarkTheme.COLORS['accent_dark_bordeaux'],
                    'foreground': DarkTheme.COLORS['text_white'],
                    'borderwidth': 0,
                    'relief': 'flat',
                    'font': ('Segoe UI', 10, 'bold'),
                    'padding': 8
                },
                'map': {
                    'background': [
                        ('active', DarkTheme.COLORS['accent_bordeaux']),
                        ('pressed', DarkTheme.COLORS['accent_light_bordeaux'])
                    ]
                }
            },
            'TFrame': {
                'configure': {
                    'background': DarkTheme.COLORS['bg_dark']
                }
            },
            'TLabelframe': {
                'configure': {
                    'background': DarkTheme.COLORS['bg_dark'],
                    'foreground': DarkTheme.COLORS['text_white'],
                    'borderwidth': 2,
                    'relief': 'groove'
                }
            },
            'TLabelframe.Label': {
                'configure': {
                    'background': DarkTheme.COLORS['bg_dark'],
                    'foreground': DarkTheme.COLORS['accent_bordeaux'],
                    'font': ('Segoe UI', 11, 'bold')
                }
            },
            'TEntry': {
                'configure': {
                    'fieldbackground': DarkTheme.COLORS['bg_light'],
                    'foreground': DarkTheme.COLORS['text_white'],
                    'borderwidth': 1,
                    'relief': 'sunken',
                    'padding': 5
                }
            },
            'TCombobox': {
                'configure': {
                    'fieldbackground': DarkTheme.COLORS['bg_light'],
                    'foreground': DarkTheme.COLORS['text_white'],
                    'background': DarkTheme.COLORS['bg_dark']
                }
            },
            'Treeview': {
                'configure': {
                    'background': DarkTheme.COLORS['bg_light'],
                    'foreground': DarkTheme.COLORS['text_white'],
                    'fieldbackground': DarkTheme.COLORS['bg_light'],
                    'borderwidth': 0
                },
                'map': {
                    'background': [('selected', DarkTheme.COLORS['accent_bordeaux'])],
                    'foreground': [('selected', DarkTheme.COLORS['text_white'])]
                }
            },
            'Treeview.Heading': {
                'configure': {
                    'background': DarkTheme.COLORS['accent_dark_bordeaux'],
                    'foreground': DarkTheme.COLORS['text_white'],
                    'relief': 'flat',
                    'font': ('Segoe UI', 9, 'bold')
                }
            }
        })
        
        style.theme_use('dark_theme')
        
        # Налаштування стилю matplotlib
        plt.style.use('dark_background')
        plt.rcParams.update({
            'axes.facecolor': DarkTheme.COLORS['bg_medium'],
            'figure.facecolor': DarkTheme.COLORS['bg_dark'],
            'axes.edgecolor': DarkTheme.COLORS['text_gray'],
            'axes.labelcolor': DarkTheme.COLORS['text_white'],
            'xtick.color': DarkTheme.COLORS['text_gray'],
            'ytick.color': DarkTheme.COLORS['text_gray'],
            'grid.color': DarkTheme.COLORS['grid_line'],
            'text.color': DarkTheme.COLORS['text_white'],
            'axes.titlecolor': DarkTheme.COLORS['accent_gold'],
            'axes.titlesize': 12,
            'axes.titleweight': 'bold',
            'axes.grid': True,
            'axes.grid.which': 'both',
            'grid.alpha': 0.2,
            'grid.linestyle': '--'
        })

# ============================================================================
# КЛАСИ ДЛЯ РОБОТИ З ДАНИМИ
# ============================================================================

@dataclass
class Detail:
    """Деталь для розкрою"""
    id: int
    name: str
    width: float
    height: float
    quantity: int
    material: str = "ДСП 16мм"
    color: str = None
    edge_type: str = "0.4 мм ПВХ"
    drilling: bool = True
    notes: str = ""

@dataclass 
class DSPSheet:
    """Лист ДСП"""
    width: float = 2800
    height: float = 2070
    thickness: float = 16
    material_type: str = "ДСП"
    price: float = 850.0
    name: str = "Стандартний лист 2800x2070"

@dataclass
class TechCard:
    """Технологічна карта"""
    id: str
    name: str
    description: str
    details: List[Detail]
    total_time: float = 0
    total_cost: float = 0
    created_date: str = ""
    material_cost: float = 0

# ============================================================================
# ГОЛОВНИЙ КЛАС ПРОГРАМИ
# ============================================================================

class DSPProductionSystem:
    def __init__(self):
        self.details = []
        self.current_sheet = DSPSheet()
        self.tech_cards = []
        self.last_efficiency = 0
        self.current_cutting_plan = None
        
        # Створення папок
        self.create_folders()
        
        # Створення GUI
        self.create_gui()
        
        # Завантаження даних
        self.load_data()
    
    def create_folders(self):
        """Створення необхідних папок"""
        folders = ['data', 'results', 'results/cutting_plans', 
                  'results/tech_cards', 'results/reports']
        for folder in folders:
            os.makedirs(folder, exist_ok=True)
    
    def create_gui(self):
        """Створення графічного інтерфейсу"""
        self.root = tk.Tk()
        self.root.title("⚙️ DSP Production System | Розкрій ДСП + Техкарти + Калькуляція")
        self.root.geometry("1400x800")
        self.root.configure(bg=DarkTheme.COLORS['bg_dark'])
        
        DarkTheme.apply_theme(self.root)
        
        # Заголовок
        self.create_header()
        
        # Основний контейнер
        self.main_container = ttk.Frame(self.root)
        self.main_container.pack(fill='both', expand=True, padx=15, pady=10)
        
        # Вкладки
        self.create_notebook()
        
        # Статус бар
        self.create_statusbar()
        
        # Запуск оновлення часу
        self.update_time()
    
    def create_header(self):
        """Заголовок програми"""
        header = tk.Frame(self.root, bg=DarkTheme.COLORS['accent_dark_bordeaux'], height=60)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        # Логотип та назва
        logo_frame = tk.Frame(header, bg=DarkTheme.COLORS['accent_dark_bordeaux'])
        logo_frame.pack(side='left', padx=30, pady=10)
        
        tk.Label(logo_frame, 
                text="⚙️ DSP", 
                font=('Segoe UI', 20, 'bold'),
                fg=DarkTheme.COLORS['text_white'],
                bg=DarkTheme.COLORS['accent_dark_bordeaux']).pack(side='left')
        
        tk.Label(logo_frame,
                text="PRODUCTION SYSTEM",
                font=('Segoe UI', 16),
                fg=DarkTheme.COLORS['accent_gold'],
                bg=DarkTheme.COLORS['accent_dark_bordeaux']).pack(side='left', padx=5)
        
        # Підзаголовок
        subtitle = tk.Label(header,
                          text="Розкрій ДСП • Технологічні карти • Калькуляція вартості",
                          font=('Segoe UI', 10),
                          fg=DarkTheme.COLORS['text_gray'],
                          bg=DarkTheme.COLORS['accent_dark_bordeaux'])
        subtitle.pack(side='left', padx=20, pady=10)
        
        # Час
        self.time_label = tk.Label(header,
                                  font=('Segoe UI', 10),
                                  fg=DarkTheme.COLORS['text_white'],
                                  bg=DarkTheme.COLORS['accent_dark_bordeaux'])
        self.time_label.pack(side='right', padx=30, pady=10)
    
    def create_notebook(self):
        """Створення вкладок"""
        style = ttk.Style()
        style.configure('Custom.TNotebook', 
                       background=DarkTheme.COLORS['bg_dark'],
                       borderwidth=0)
        style.configure('Custom.TNotebook.Tab',
                       background=DarkTheme.COLORS['bg_medium'],
                       foreground=DarkTheme.COLORS['text_white'],
                       padding=[15, 5],
                       font=('Segoe UI', 10, 'bold'))
        style.map('Custom.TNotebook.Tab',
                 background=[('selected', DarkTheme.COLORS['accent_bordeaux'])],
                 foreground=[('selected', DarkTheme.COLORS['text_white'])])
        
        self.notebook = ttk.Notebook(self.main_container, style='Custom.TNotebook')
        self.notebook.pack(fill='both', expand=True)
        
        # Створення вкладок
        self.tab_cutting = self.create_cutting_tab()
        self.tab_tech = self.create_tech_cards_tab()
        self.tab_calc = self.create_calculation_tab()
        self.tab_reports = self.create_reports_tab()
        
        self.notebook.add(self.tab_cutting, text='✂️ РОЗКРІЙ ДСП')
        self.notebook.add(self.tab_tech, text='📋 ТЕХНОЛОГІЧНІ КАРТИ')
        self.notebook.add(self.tab_calc, text='💰 КАЛЬКУЛЯЦІЯ')
        self.notebook.add(self.tab_reports, text='📊 ЗВІТИ')
    
    def create_cutting_tab(self):
        """Вкладка розкрою ДСП"""
        tab = tk.Frame(self.notebook, bg=DarkTheme.COLORS['bg_dark'])
        
        # Розділення на дві частини
        paned = tk.PanedWindow(tab, orient='horizontal', bg=DarkTheme.COLORS['bg_dark'])
        paned.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Ліва панель - введення даних
        left_panel = tk.Frame(paned, bg=DarkTheme.COLORS['bg_medium'])
        paned.add(left_panel, width=450)
        
        # Права панель - візуалізація та результати
        right_panel = tk.Frame(paned, bg=DarkTheme.COLORS['bg_dark'])
        paned.add(right_panel)
        
        # ===== ЛІВА ПАНЕЛЬ =====
        # Заголовок
        tk.Label(left_panel, 
                text="ПАРАМЕТРИ РОЗКРОЮ",
                font=('Segoe UI', 12, 'bold'),
                fg=DarkTheme.COLORS['accent_gold'],
                bg=DarkTheme.COLORS['bg_medium']).pack(pady=(15, 10))
        
        # Вибір листа ДСП
        sheet_frame = self.create_label_frame(left_panel, "Лист ДСП")
        self.sheet_var = tk.StringVar(value="2800x2070")
        
        sheets = [
            ("2800x2070 мм (Стандарт)", "2800x2070"),
            ("2440x1830 мм (Малий)", "2440x1830"),
            ("2750x1830 мм (Євро)", "2750x1830"),
            ("Користувацький", "custom")
        ]
        
        for text, value in sheets:
            rb = tk.Radiobutton(sheet_frame,
                               text=text,
                               variable=self.sheet_var,
                               value=value,
                               font=('Segoe UI', 10),
                               fg=DarkTheme.COLORS['text_white'],
                               bg=DarkTheme.COLORS['bg_medium'],
                               selectcolor=DarkTheme.COLORS['bg_dark'],
                               activebackground=DarkTheme.COLORS['bg_medium'],
                               activeforeground=DarkTheme.COLORS['text_white'])
            rb.pack(anchor='w', padx=15, pady=2)
        
        # Поля для користувацького розміру
        self.custom_frame = tk.Frame(sheet_frame, bg=DarkTheme.COLORS['bg_medium'])
        self.custom_frame.pack_forget()  # Спочатку приховано
        
        tk.Label(self.custom_frame,
                text="Ширина:",
                font=('Segoe UI', 9),
                fg=DarkTheme.COLORS['text_gray'],
                bg=DarkTheme.COLORS['bg_medium']).pack(side='left', padx=(15, 5))
        
        self.custom_width = tk.Entry(self.custom_frame,
                                    width=8,
                                    font=('Segoe UI', 9),
                                    bg=DarkTheme.COLORS['bg_light'],
                                    fg=DarkTheme.COLORS['text_white'])
        self.custom_width.pack(side='left', padx=5)
        self.custom_width.insert(0, "2800")
        
        tk.Label(self.custom_frame,
                text="Висота:",
                font=('Segoe UI', 9),
                fg=DarkTheme.COLORS['text_gray'],
                bg=DarkTheme.COLORS['bg_medium']).pack(side='left', padx=(10, 5))
        
        self.custom_height = tk.Entry(self.custom_frame,
                                     width=8,
                                     font=('Segoe UI', 9),
                                     bg=DarkTheme.COLORS['bg_light'],
                                     fg=DarkTheme.COLORS['text_white'])
        self.custom_height.pack(side='left')
        self.custom_height.insert(0, "2070")
        
        # Додавання деталей
        detail_frame = self.create_label_frame(left_panel, "Додати деталь")
        
        # Поля введення
        fields = [
            ("Назва:", "detail_name", 15),
            ("Ширина (мм):", "detail_width", 8),
            ("Висота (мм):", "detail_height", 8),
            ("Кількість:", "detail_qty", 5)
        ]
        
        for label, attr_name, width in fields:
            frame = tk.Frame(detail_frame, bg=DarkTheme.COLORS['bg_medium'])
            frame.pack(fill='x', padx=10, pady=3)
            
            tk.Label(frame,
                    text=label,
                    font=('Segoe UI', 9),
                    fg=DarkTheme.COLORS['text_gray'],
                    bg=DarkTheme.COLORS['bg_medium']).pack(side='left')
            
            entry = tk.Entry(frame,
                            width=width,
                            font=('Segoe UI', 9),
                            bg=DarkTheme.COLORS['bg_light'],
                            fg=DarkTheme.COLORS['text_white'])
            entry.pack(side='right', padx=5)
            
            if attr_name == "detail_qty":
                entry.insert(0, "1")
            
            setattr(self, attr_name, entry)
        
        # Кнопка додавання
        tk.Button(detail_frame,
                 text="➕ ДОДАТИ ДЕТАЛЬ",
                 font=('Segoe UI', 10, 'bold'),
                 bg=DarkTheme.COLORS['accent_dark_bordeaux'],
                 fg=DarkTheme.COLORS['text_white'],
                 activebackground=DarkTheme.COLORS['accent_bordeaux'],
                 bd=0,
                 padx=15,
                 pady=6,
                 command=self.add_detail).pack(pady=10)
        
        # Список деталей
        list_frame = self.create_label_frame(left_panel, "Список деталей")
        
        # Treeview
        columns = ('№', 'Назва', 'Розмір', 'К-сть', 'Площа (мм²)')
        self.details_tree = ttk.Treeview(list_frame,
                                        columns=columns,
                                        height=10,
                                        show='headings')
        
        col_widths = [40, 100, 70, 50, 80]
        for col, width in zip(columns, col_widths):
            self.details_tree.heading(col, text=col)
            self.details_tree.column(col, width=width, anchor='center')
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.details_tree.yview)
        self.details_tree.configure(yscrollcommand=scrollbar.set)
        
        self.details_tree.pack(side='left', fill='both', expand=True, padx=5, pady=5)
        scrollbar.pack(side='right', fill='y', pady=5)
        
        # Кнопки керування
        btn_frame = tk.Frame(list_frame, bg=DarkTheme.COLORS['bg_medium'])
        btn_frame.pack(fill='x', pady=(0, 5), padx=5)
        
        tk.Button(btn_frame,
                 text="🗑️ ВИДАЛИТИ",
                 font=('Segoe UI', 9),
                 bg=DarkTheme.COLORS['error'],
                 fg=DarkTheme.COLORS['text_white'],
                 command=self.delete_detail,
                 padx=10).pack(side='left', padx=2)
        
        tk.Button(btn_frame,
                 text="♻️ ОЧИСТИТИ",
                 font=('Segoe UI', 9),
                 bg=DarkTheme.COLORS['warning'],
                 fg=DarkTheme.COLORS['text_white'],
                 command=self.clear_details,
                 padx=10).pack(side='left', padx=2)
        
        # Кнопка розрахунку
        tk.Button(left_panel,
                 text="🚀 РОЗРАХУВАТИ РОЗКРІЙ",
                 font=('Segoe UI', 11, 'bold'),
                 bg=DarkTheme.COLORS['accent_bordeaux'],
                 fg=DarkTheme.COLORS['text_white'],
                 activebackground=DarkTheme.COLORS['accent_light_bordeaux'],
                 bd=0,
                 padx=20,
                 pady=12,
                 command=self.calculate_cutting).pack(pady=15, fill='x', padx=15)
        
        # Обробник зміни радіокнопки
        self.sheet_var.trace('w', lambda *args: self.on_sheet_change())
        
        # ===== ПРАВА ПАНЕЛЬ =====
        # Верхня частина - графіка
        viz_frame = tk.Frame(right_panel, bg=DarkTheme.COLORS['bg_dark'])
        viz_frame.pack(fill='both', expand=True, padx=5, pady=(0, 10))
        
        tk.Label(viz_frame,
                text="ВІЗУАЛІЗАЦІЯ РОЗКРОЮ",
                font=('Segoe UI', 12, 'bold'),
                fg=DarkTheme.COLORS['accent_gold'],
                bg=DarkTheme.COLORS['bg_dark']).pack(pady=(5, 5))
        
        self.fig, self.ax = plt.subplots(figsize=(10, 7))
        self.canvas = FigureCanvasTkAgg(self.fig, viz_frame)
        self.canvas.get_tk_widget().pack(fill='both', expand=True, padx=10, pady=5)
        
        # Нижня частина - результати
        results_frame = self.create_label_frame(right_panel, "РЕЗУЛЬТАТИ РОЗКРОЮ")
        results_frame.pack(fill='x', padx=5, pady=5)
        
        # Детальні результати
        self.result_text = scrolledtext.ScrolledText(results_frame,
                                                    height=12,
                                                    font=('Consolas', 9),
                                                    bg=DarkTheme.COLORS['bg_light'],
                                                    fg=DarkTheme.COLORS['text_white'])
        self.result_text.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Кнопки експорту
        export_frame = tk.Frame(results_frame, bg=DarkTheme.COLORS['bg_medium'])
        export_frame.pack(fill='x', padx=10, pady=(0, 10))
        
        buttons = [
            ("💾 Зберегти план", self.save_cutting_plan),
            ("🖼️ Експорт PNG", self.export_image),
            ("📄 Звіт", self.export_report),
            ("📋 Створити техкарту", self.create_tech_card_from_cutting)
        ]
        
        for text, command in buttons:
            tk.Button(export_frame,
                     text=text,
                     font=('Segoe UI', 9),
                     bg=DarkTheme.COLORS['accent_dark_bordeaux'],
                     fg=DarkTheme.COLORS['text_white'],
                     command=command,
                     padx=10,
                     pady=4).pack(side='left', padx=3)
        
        return tab
    
    def create_tech_cards_tab(self):
        """Вкладка технологічних карт"""
        tab = tk.Frame(self.notebook, bg=DarkTheme.COLORS['bg_dark'])
        
        # Дві колонки
        paned = tk.PanedWindow(tab, orient='horizontal', bg=DarkTheme.COLORS['bg_dark'])
        paned.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Ліва колонка - створення
        left_col = tk.Frame(paned, bg=DarkTheme.COLORS['bg_medium'])
        paned.add(left_col, width=500)
        
        # Права колонка - список та перегляд
        right_col = tk.Frame(paned, bg=DarkTheme.COLORS['bg_dark'])
        paned.add(right_col)
        
        # ===== ЛІВА КОЛОНКА =====
        tk.Label(left_col,
                text="СТВОРЕННЯ ТЕХНОЛОГІЧНОЇ КАРТИ",
                font=('Segoe UI', 12, 'bold'),
                fg=DarkTheme.COLORS['accent_gold'],
                bg=DarkTheme.COLORS['bg_medium']).pack(pady=(15, 10))
        
        # Основна інформація
        info_frame = self.create_label_frame(left_col, "Основна інформація")
        
        fields = [
            ("Назва виробу:", "tech_name", 25),
            ("Код виробу:", "tech_code", 15)
        ]
        
        for label, attr_name, width in fields:
            frame = tk.Frame(info_frame, bg=DarkTheme.COLORS['bg_medium'])
            frame.pack(fill='x', padx=10, pady=4)
            
            tk.Label(frame,
                    text=label,
                    font=('Segoe UI', 9),
                    fg=DarkTheme.COLORS['text_gray'],
                    bg=DarkTheme.COLORS['bg_medium']).pack(side='left')
            
            entry = tk.Entry(frame,
                            width=width,
                            font=('Segoe UI', 9),
                            bg=DarkTheme.COLORS['bg_light'],
                            fg=DarkTheme.COLORS['text_white'])
            entry.pack(side='right', padx=5)
            
            setattr(self, attr_name, entry)
        
        tk.Label(info_frame,
                text="Опис:",
                font=('Segoe UI', 9),
                fg=DarkTheme.COLORS['text_gray'],
                bg=DarkTheme.COLORS['bg_medium']).pack(anchor='w', padx=10, pady=(5, 0))
        
        self.tech_desc = scrolledtext.ScrolledText(info_frame,
                                                  height=4,
                                                  font=('Segoe UI', 9),
                                                  bg=DarkTheme.COLORS['bg_light'],
                                                  fg=DarkTheme.COLORS['text_white'])
        self.tech_desc.pack(fill='x', padx=10, pady=(2, 5))
        
        # Деталі виробу
        details_frame = self.create_label_frame(left_col, "Деталі виробу")
        
        # Таблиця деталей
        columns = ('№', 'Назва', 'Ширина', 'Висота', 'К-сть')
        self.tech_details_tree = ttk.Treeview(details_frame,
                                            columns=columns,
                                            height=6,
                                            show='headings')
        
        col_widths = [40, 120, 60, 60, 50]
        for col, width in zip(columns, col_widths):
            self.tech_details_tree.heading(col, text=col)
            self.tech_details_tree.column(col, width=width, anchor='center')
        
        scrollbar = ttk.Scrollbar(details_frame, orient='vertical', command=self.tech_details_tree.yview)
        self.tech_details_tree.configure(yscrollcommand=scrollbar.set)
        
        self.tech_details_tree.pack(side='left', fill='both', expand=True, padx=5, pady=5)
        scrollbar.pack(side='right', fill='y', pady=5)
        
        # Кнопки керування деталями
        detail_btn_frame = tk.Frame(details_frame, bg=DarkTheme.COLORS['bg_medium'])
        detail_btn_frame.pack(fill='x', padx=5, pady=(0, 5))
        
        tk.Button(detail_btn_frame,
                 text="➕ Додати",
                 font=('Segoe UI', 8),
                 bg=DarkTheme.COLORS['accent_dark_bordeaux'],
                 fg=DarkTheme.COLORS['text_white'],
                 command=self.add_tech_detail,
                 padx=8).pack(side='left', padx=2)
        
        tk.Button(detail_btn_frame,
                 text="🗑️ Видалити",
                 font=('Segoe UI', 8),
                 bg=DarkTheme.COLORS['error'],
                 fg=DarkTheme.COLORS['text_white'],
                 command=self.delete_tech_detail,
                 padx=8).pack(side='left', padx=2)
        
        # Кнопка створення
        tk.Button(left_col,
                 text="✅ СТВОРИТИ ТЕХКАРТУ",
                 font=('Segoe UI', 11, 'bold'),
                 bg=DarkTheme.COLORS['success'],
                 fg=DarkTheme.COLORS['text_white'],
                 command=self.create_tech_card,
                 padx=20,
                 pady=10).pack(pady=15, fill='x', padx=15)
        
        # ===== ПРАВА КОЛОНКА =====
        tk.Label(right_col,
                text="СПИСОК ТЕХНОЛОГІЧНИХ КАРТ",
                font=('Segoe UI', 12, 'bold'),
                fg=DarkTheme.COLORS['accent_gold'],
                bg=DarkTheme.COLORS['bg_dark']).pack(pady=(15, 10))
        
        # Treeview для техкарт
        columns = ('Код', 'Назва', 'Деталей', 'Вартість (грн)')
        self.tech_cards_tree = ttk.Treeview(right_col,
                                          columns=columns,
                                          height=12,
                                          show='headings')
        
        col_widths = [80, 180, 70, 100]
        for col, width in zip(columns, col_widths):
            self.tech_cards_tree.heading(col, text=col)
            self.tech_cards_tree.column(col, width=width, anchor='center')
        
        scrollbar = ttk.Scrollbar(right_col, orient='vertical', command=self.tech_cards_tree.yview)
        self.tech_cards_tree.configure(yscrollcommand=scrollbar.set)
        
        self.tech_cards_tree.pack(side='top', fill='both', expand=True, padx=15, pady=5)
        scrollbar.pack(side='right', fill='y', padx=(0, 15))
        
        # Кнопки керування техкартами
        card_btn_frame = tk.Frame(right_col, bg=DarkTheme.COLORS['bg_dark'])
        card_btn_frame.pack(fill='x', padx=15, pady=5)
        
        buttons = [
            ("👁️ Переглянути", self.view_tech_card),
            ("✏️ Редагувати", self.edit_tech_card),
            ("🗑️ Видалити", self.delete_tech_card),
            ("📄 Експорт", self.export_tech_card)
        ]
        
        for text, command in buttons:
            tk.Button(card_btn_frame,
                     text=text,
                     font=('Segoe UI', 8),
                     bg=DarkTheme.COLORS['accent_dark_bordeaux'],
                     fg=DarkTheme.COLORS['text_white'],
                     command=command,
                     padx=8).pack(side='left', padx=2)
        
        # Інформація про вибрану техкарту
        self.tech_card_info = scrolledtext.ScrolledText(right_col,
                                                       height=10,
                                                       font=('Consolas', 9),
                                                       bg=DarkTheme.COLORS['bg_light'],
                                                       fg=DarkTheme.COLORS['text_white'])
        self.tech_card_info.pack(fill='x', padx=15, pady=(0, 15))
        
        return tab
    
    def create_calculation_tab(self):
        """Вкладка калькуляції вартості"""
        tab = tk.Frame(self.notebook, bg=DarkTheme.COLORS['bg_dark'])
        
        # Дві колонки
        paned = tk.PanedWindow(tab, orient='horizontal', bg=DarkTheme.COLORS['bg_dark'])
        paned.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Ліва колонка - введення даних
        left_col = tk.Frame(paned, bg=DarkTheme.COLORS['bg_medium'])
        paned.add(left_col, width=450)
        
        # Права колонка - результати
        right_col = tk.Frame(paned, bg=DarkTheme.COLORS['bg_dark'])
        paned.add(right_col)
        
        # ===== ЛІВА КОЛОНКА =====
        tk.Label(left_col,
                text="КАЛЬКУЛЯЦІЯ СОБІВАРТОСТІ",
                font=('Segoe UI', 12, 'bold'),
                fg=DarkTheme.COLORS['accent_gold'],
                bg=DarkTheme.COLORS['bg_medium']).pack(pady=(15, 10))
        
        # Вартість матеріалів
        materials_frame = self.create_label_frame(left_col, "Вартість матеріалів")
        
        material_fields = [
            ("ДСП (грн/м²):", "calc_dsp_price", "450"),
            ("Кромка (грн/м):", "calc_edge_price", "8"),
            ("Фурнітура (грн):", "calc_hardware_price", "150"),
            ("Фарба/лак (грн/м²):", "calc_paint_price", "25"),
            ("Інші матеріали (грн):", "calc_other_materials", "50")
        ]
        
        for label, attr_name, default in material_fields:
            frame = tk.Frame(materials_frame, bg=DarkTheme.COLORS['bg_medium'])
            frame.pack(fill='x', padx=10, pady=3)
            
            tk.Label(frame,
                    text=label,
                    font=('Segoe UI', 9),
                    fg=DarkTheme.COLORS['text_gray'],
                    bg=DarkTheme.COLORS['bg_medium']).pack(side='left')
            
            entry = tk.Entry(frame,
                            width=12,
                            font=('Segoe UI', 9),
                            bg=DarkTheme.COLORS['bg_light'],
                            fg=DarkTheme.COLORS['text_white'])
            entry.pack(side='right', padx=5)
            entry.insert(0, default)
            
            setattr(self, attr_name, entry)
        
        # Вартість робіт
        work_frame = self.create_label_frame(left_col, "Вартість робіт")
        
        work_fields = [
            ("Розкрій (грн/год):", "calc_cutting_rate", "120"),
            ("Кромкування (грн/год):", "calc_edging_rate", "100"),
            ("Свердління (грн/год):", "calc_drilling_rate", "110"),
            ("Складання (грн/год):", "calc_assembly_rate", "130")
        ]
        
        for label, attr_name, default in work_fields:
            frame = tk.Frame(work_frame, bg=DarkTheme.COLORS['bg_medium'])
            frame.pack(fill='x', padx=10, pady=3)
            
            tk.Label(frame,
                    text=label,
                    font=('Segoe UI', 9),
                    fg=DarkTheme.COLORS['text_gray'],
                    bg=DarkTheme.COLORS['bg_medium']).pack(side='left')
            
            entry = tk.Entry(frame,
                            width=12,
                            font=('Segoe UI', 9),
                            bg=DarkTheme.COLORS['bg_light'],
                            fg=DarkTheme.COLORS['text_white'])
            entry.pack(side='right', padx=5)
            entry.insert(0, default)
            
            setattr(self, attr_name, entry)
        
        # Надбавки
        markup_frame = self.create_label_frame(left_col, "Надбавки та накладні витрати")
        
        markup_fields = [
            ("Накладні витрати (%):", "calc_overhead", "25"),
            ("Прибуток (%):", "calc_profit", "30"),
            ("ПДВ (%):", "calc_vat", "20")
        ]
        
        for label, attr_name, default in markup_fields:
            frame = tk.Frame(markup_frame, bg=DarkTheme.COLORS['bg_medium'])
            frame.pack(fill='x', padx=10, pady=3)
            
            tk.Label(frame,
                    text=label,
                    font=('Segoe UI', 9),
                    fg=DarkTheme.COLORS['text_gray'],
                    bg=DarkTheme.COLORS['bg_medium']).pack(side='left')
            
            entry = tk.Entry(frame,
                            width=12,
                            font=('Segoe UI', 9),
                            bg=DarkTheme.COLORS['bg_light'],
                            fg=DarkTheme.COLORS['text_white'])
            entry.pack(side='right', padx=5)
            entry.insert(0, default)
            
            setattr(self, attr_name, entry)
        
        # Вибір техкарти для розрахунку
        select_frame = self.create_label_frame(left_col, "Оберіть технологічну карту")
        
        self.calc_tech_card_var = tk.StringVar()
        self.calc_tech_card_combo = ttk.Combobox(select_frame,
                                                textvariable=self.calc_tech_card_var,
                                                font=('Segoe UI', 9),
                                                state='readonly')
        self.calc_tech_card_combo.pack(fill='x', padx=10, pady=8)
        
        # Кнопка розрахунку
        tk.Button(left_col,
                 text="🧮 РОЗРАХУВАТИ СОБІВАРТІСТЬ",
                 font=('Segoe UI', 11, 'bold'),
                 bg=DarkTheme.COLORS['accent_bordeaux'],
                 fg=DarkTheme.COLORS['text_white'],
                 command=self.calculate_cost,
                 padx=20,
                 pady=12).pack(pady=15, fill='x', padx=15)
        
        # ===== ПРАВА КОЛОНКА =====
        # Результати розрахунку
        results_frame = tk.Frame(right_col, bg=DarkTheme.COLORS['bg_dark'])
        results_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        tk.Label(results_frame,
                text="РЕЗУЛЬТАТИ РОЗРАХУНКУ",
                font=('Segoe UI', 12, 'bold'),
                fg=DarkTheme.COLORS['accent_gold'],
                bg=DarkTheme.COLORS['bg_dark']).pack(pady=(0, 10))
        
        # Графік структури вартості
        self.calc_fig, self.calc_ax = plt.subplots(figsize=(9, 5))
        self.calc_canvas = FigureCanvasTkAgg(self.calc_fig, results_frame)
        self.calc_canvas.get_tk_widget().pack(fill='both', expand=True, pady=5)
        
        # Детальні результати
        self.calc_results_text = scrolledtext.ScrolledText(results_frame,
                                                          height=12,
                                                          font=('Consolas', 9),
                                                          bg=DarkTheme.COLORS['bg_light'],
                                                          fg=DarkTheme.COLORS['text_white'])
        self.calc_results_text.pack(fill='both', expand=True, pady=(10, 0))
        
        return tab
    
    def create_reports_tab(self):
        """Вкладка звітів та аналітики"""
        tab = tk.Frame(self.notebook, bg=DarkTheme.COLORS['bg_dark'])
        
        tk.Label(tab,
                text="📊 ЗВІТИ ТА АНАЛІТИКА",
                font=('Segoe UI', 14, 'bold'),
                fg=DarkTheme.COLORS['accent_gold'],
                bg=DarkTheme.COLORS['bg_dark']).pack(pady=20)
        
        # Кнопки генерації звітів
        reports_frame = tk.Frame(tab, bg=DarkTheme.COLORS['bg_dark'])
        reports_frame.pack(expand=True)
        
        reports = [
            ("📈 Звіт по розкрою", self.generate_cutting_report),
            ("📋 Технологічні карти", self.generate_tech_report),
            ("💰 Фінансовий аналіз", self.generate_financial_report)
        ]
        
        for i, (text, command) in enumerate(reports):
            btn = tk.Button(reports_frame,
                          text=text,
                          font=('Segoe UI', 10, 'bold'),
                          bg=DarkTheme.COLORS['accent_dark_bordeaux'],
                          fg=DarkTheme.COLORS['text_white'],
                          command=command,
                          width=22,
                          height=2,
                          padx=15,
                          pady=8)
            btn.grid(row=i//2, column=i%2, padx=15, pady=10)
        
        # Область для звіту
        self.report_text = scrolledtext.ScrolledText(tab,
                                                    height=20,
                                                    font=('Consolas', 10),
                                                    bg=DarkTheme.COLORS['bg_light'],
                                                    fg=DarkTheme.COLORS['text_white'])
        self.report_text.pack(fill='both', expand=True, padx=15, pady=15)
        
        return tab
    
    def create_statusbar(self):
        """Створення статус бару"""
        self.status_frame = tk.Frame(self.root,
                                    bg=DarkTheme.COLORS['bg_medium'],
                                    height=30)
        self.status_frame.pack(side='bottom', fill='x')
        self.status_frame.pack_propagate(False)
        
        # Статус
        self.status_var = tk.StringVar(value="✅ Система готова до роботи")
        self.status_label = tk.Label(self.status_frame,
                                    textvariable=self.status_var,
                                    font=('Segoe UI', 9),
                                    fg=DarkTheme.COLORS['text_white'],
                                    bg=DarkTheme.COLORS['bg_medium'])
        self.status_label.pack(side='left', padx=20)
        
        # Лічильник деталей
        self.detail_count_var = tk.StringVar(value="Деталей: 0")
        self.detail_count_label = tk.Label(self.status_frame,
                                          textvariable=self.detail_count_var,
                                          font=('Segoe UI', 9),
                                          fg=DarkTheme.COLORS['text_gray'],
                                          bg=DarkTheme.COLORS['bg_medium'])
        self.detail_count_label.pack(side='left', padx=20)
        
        # Версія
        version_label = tk.Label(self.status_frame,
                                text="v1.0.0 | DSP Production System",
                                font=('Segoe UI', 8),
                                fg=DarkTheme.COLORS['text_dark'],
                                bg=DarkTheme.COLORS['bg_medium'])
        version_label.pack(side='right', padx=20)
    
    def create_label_frame(self, parent, text):
        """Створення рамки з заголовком"""
        frame = tk.LabelFrame(parent,
                             text=text,
                             font=('Segoe UI', 10, 'bold'),
                             fg=DarkTheme.COLORS['text_white'],
                             bg=DarkTheme.COLORS['bg_medium'],
                             relief='groove',
                             borderwidth=2)
        frame.pack(fill='x', padx=10, pady=8)
        return frame
    
    # ============================================================================
    # ОСНОВНА ЛОГІКА РОЗКРОЮ
    # ============================================================================
    
    def on_sheet_change(self):
        """Обробник зміни типу листа"""
        if self.sheet_var.get() == "custom":
            self.custom_frame.pack(fill='x', pady=5, padx=15)
        else:
            self.custom_frame.pack_forget()
    
    def add_detail(self):
        """Додати деталь до списку"""
        try:
            name = self.detail_name.get()
            width = float(self.detail_width.get())
            height = float(self.detail_height.get())
            qty = int(self.detail_qty.get())
            
            if not name or width <= 0 or height <= 0 or qty <= 0:
                self.show_message("Помилка", "Заповніть всі поля коректно!", "error")
                return
            
            # Автоматичне призначення кольору
            colors = ['#8B0000', '#006400', '#00008B', '#8B008B', '#8B4513', '#2F4F4F']
            color = colors[len(self.details) % len(colors)]
            
            detail = Detail(
                id=len(self.details) + 1,
                name=name,
                width=width,
                height=height,
                quantity=qty,
                color=color
            )
            
            self.details.append(detail)
            
            # Додавання до таблиці
            area = width * height * qty
            self.details_tree.insert('', 'end', values=(
                detail.id,
                detail.name,
                f"{width}×{height}",
                qty,
                f"{area:,.0f}"
            ))
            
            # Очищення полів
            self.detail_name.delete(0, tk.END)
            self.detail_width.delete(0, tk.END)
            self.detail_height.delete(0, tk.END)
            self.detail_qty.delete(0, tk.END)
            self.detail_qty.insert(0, "1")
            
            # Оновлення статусу
            self.update_detail_count()
            self.show_message("Успіх", f"Деталь '{name}' додана!", "success")
            
        except ValueError:
            self.show_message("Помилка", "Невірний формат даних!", "error")
    
    def delete_detail(self):
        """Видалити вибрану деталь"""
        selection = self.details_tree.selection()
        if not selection:
            self.show_message("Увага", "Виберіть деталь для видалення!", "warning")
            return
        
        for item in selection:
            index = int(self.details_tree.item(item, 'values')[0]) - 1
            if 0 <= index < len(self.details):
                del self.details[index]
            self.details_tree.delete(item)
        
        # Оновлення ID
        for i, detail in enumerate(self.details):
            detail.id = i + 1
        
        self.update_detail_count()
        self.show_message("Інформація", "Деталь видалена", "info")
    
    def clear_details(self):
        """Очистити всі деталі"""
        if not self.details:
            return
        
        if messagebox.askyesno("Підтвердження", "Видалити всі деталі?"):
            self.details.clear()
            for item in self.details_tree.get_children():
                self.details_tree.delete(item)
            self.update_detail_count()
            self.show_message("Інформація", "Всі деталі видалені", "info")
    
    def calculate_cutting(self):
        """Розрахувати оптимальний розкрій"""
        if not self.details:
            self.show_message("Помилка", "Спочатку додайте деталі!", "error")
            return
        
        # Отримання розміру листа
        try:
            sheet_size = self.sheet_var.get()
            if sheet_size == "custom":
                width = float(self.custom_width.get())
                height = float(self.custom_height.get())
                self.current_sheet = DSPSheet(width=width, height=height)
            else:
                sizes = sheet_size.split('x')
                self.current_sheet = DSPSheet(width=float(sizes[0]), height=float(sizes[1]))
        except ValueError:
            self.show_message("Помилка", "Невірний розмір листа!", "error")
            return
        
        # Візуалізація процесу
        self.visualize_cutting_process()
    
    def visualize_cutting_process(self):
        """Візуалізація процесу розкрою"""
        self.ax.clear()
        
        sheet = self.current_sheet
        details = self.details
        
        # Малюємо лист
        self.ax.add_patch(Rectangle((0, 0), sheet.width, sheet.height,
                                   facecolor='none',
                                   edgecolor=DarkTheme.COLORS['text_white'],
                                   linewidth=2,
                                   alpha=0.3))
        
        # Алгоритм розміщення (спрощений)
        placements = []
        x, y = 50, 50  # Відступи від країв
        row_height = 0
        total_area = 0
        sheet_area = sheet.width * sheet.height
        
        for detail in details:
            for _ in range(detail.quantity):
                if x + detail.width <= sheet.width - 50:
                    placements.append({
                        'x': x,
                        'y': y,
                        'width': detail.width,
                        'height': detail.height,
                        'detail': detail
                    })
                    
                    # Малюємо деталь
                    rect = Rectangle((x, y), detail.width, detail.height,
                                    facecolor=detail.color or '#8B0000',
                                    edgecolor='white',
                                    linewidth=1,
                                    alpha=0.7)
                    self.ax.add_patch(rect)
                    
                    # Підпис
                    self.ax.text(x + detail.width/2, y + detail.height/2,
                               f"{detail.name[:8]}\n{detail.width}×{detail.height}",
                               ha='center', va='center',
                               color='white',
                               fontsize=7,
                               fontweight='bold')
                    
                    x += detail.width + 5  # Відступ між деталями
                    row_height = max(row_height, detail.height)
                    total_area += detail.width * detail.height
                    
                else:
                    # Новий ряд
                    y += row_height + 5
                    x = 50
                    row_height = 0
                    
                    if y + detail.height <= sheet.height - 50:
                        placements.append({
                            'x': x,
                            'y': y,
                            'width': detail.width,
                            'height': detail.height,
                            'detail': detail
                        })
                        
                        rect = Rectangle((x, y), detail.width, detail.height,
                                        facecolor=detail.color or '#8B0000',
                                        edgecolor='white',
                                        linewidth=1,
                                        alpha=0.7)
                        self.ax.add_patch(rect)
                        
                        self.ax.text(x + detail.width/2, y + detail.height/2,
                                   f"{detail.name[:8]}\n{detail.width}×{detail.height}",
                                   ha='center', va='center',
                                   color='white',
                                   fontsize=7,
                                   fontweight='bold')
                        
                        x += detail.width + 5
                        row_height = detail.height
                        total_area += detail.width * detail.height
        
        # Налаштування графіку
        self.ax.set_xlim(0, sheet.width)
        self.ax.set_ylim(0, sheet.height)
        self.ax.set_aspect('equal')
        self.ax.set_xlabel('Ширина (мм)', fontsize=10, fontweight='bold')
        self.ax.set_ylabel('Висота (мм)', fontsize=10, fontweight='bold')
        
        # Розрахунок ефективності
        efficiency = (total_area / sheet_area) * 100
        self.last_efficiency = efficiency
        
        # Заголовок з ефективністю
        color = DarkTheme.COLORS['success'] if efficiency > 75 else DarkTheme.COLORS['warning'] if efficiency > 50 else DarkTheme.COLORS['error']
        self.ax.set_title(f'РОЗКРІЙ ДСП | Ефективність: {efficiency:.1f}%',
                         fontsize=12, fontweight='bold', color=color, pad=15)
        
        # Сітка
        self.ax.grid(True, color=DarkTheme.COLORS['grid_line'], alpha=0.2, linestyle='--')
        
        self.canvas.draw()
        
        # Оновлення результатів
        self.update_cutting_results(placements, efficiency)
        self.current_cutting_plan = placements
        
        # Оновлення статусу
        self.show_message("Успіх", f"Розкрій розраховано! Ефективність: {efficiency:.1f}%", "success")
    
    def update_cutting_results(self, placements, efficiency):
        """Оновити результати розкрою"""
        sheet = self.current_sheet
        sheet_area = sheet.width * sheet.height
        
        # Розрахунок статистики
        total_area = sum(p['width'] * p['height'] for p in placements)
        waste_area = sheet_area - total_area
        waste_percent = 100 - efficiency
        
        # Детальні результати
        result_text = f"""
{'='*60}
                РЕЗУЛЬТАТИ РОЗКРОЮ ДСП
{'='*60}

📐 ПАРАМЕТРИ ЛИСТА:
   • Розмір: {sheet.width} × {sheet.height} мм
   • Площа: {sheet_area/1000000:.3f} м²
   • Тип: {sheet.material_type} {sheet.thickness}мм
   • Вартість: {sheet.price} грн

📊 СТАТИСТИКА РОЗКРОЮ:
   • Загальна кількість деталей: {len(placements)} шт.
   • Кількість типів деталей: {len(self.details)} видів
   • Загальна площа деталей: {total_area/1000000:.3f} м²
   • Площа відходів: {waste_area/1000000:.3f} м²
   • Відсоток відходів: {waste_percent:.1f}%

⭐ ЕФЕКТИВНІСТЬ ВИКОРИСТАННЯ МАТЕРІАЛУ: {efficiency:.1f}%

💰 ЕКОНОМІЧНИЙ РОЗРАХУНОК:
   • Вартість матеріалу деталей: {(total_area/sheet_area)*sheet.price:.2f} грн
   • Втрати на відходах: {(waste_area/sheet_area)*sheet.price:.2f} грн

{'='*60}
ДЕТАЛЬНА ІНФОРМАЦІЯ:
{'='*60}
"""
        
        for detail in self.details:
            area = detail.width * detail.height * detail.quantity
            result_text += f"\n🔹 {detail.name}:"
            result_text += f"\n   Розмір: {detail.width} × {detail.height} мм"
            result_text += f"\n   Кількість: {detail.quantity} шт."
            result_text += f"\n   Площа: {area/1000000:.3f} м²"
            result_text += f"\n   {'─'*40}"
        
        result_text += f"\n\n{'='*60}\n"
        result_text += f"Дата розрахунку: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        result_text += f"{'='*60}"
        
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(1.0, result_text)
    
    # ============================================================================
    # ТЕХНОЛОГІЧНІ КАРТИ
    # ============================================================================
    
    def add_tech_detail(self):
        """Додати деталь до технологічної карти"""
        # Простий діалог для додавання деталі
        dialog = tk.Toplevel(self.root)
        dialog.title("Додати деталь")
        dialog.geometry("350x250")
        dialog.configure(bg=DarkTheme.COLORS['bg_medium'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog,
                text="Додати нову деталь",
                font=('Segoe UI', 11, 'bold'),
                fg=DarkTheme.COLORS['accent_gold'],
                bg=DarkTheme.COLORS['bg_medium']).pack(pady=10)
        
        fields = [
            ("Назва деталі:", "dialog_name"),
            ("Ширина (мм):", "dialog_width"),
            ("Висота (мм):", "dialog_height"),
            ("Кількість:", "dialog_quantity")
        ]
        
        entries = {}
        
        for i, (label, key) in enumerate(fields):
            frame = tk.Frame(dialog, bg=DarkTheme.COLORS['bg_medium'])
            frame.pack(fill='x', padx=20, pady=5)
            
            tk.Label(frame,
                    text=label,
                    font=('Segoe UI', 9),
                    fg=DarkTheme.COLORS['text_gray'],
                    bg=DarkTheme.COLORS['bg_medium']).pack(side='left')
            
            default = "1" if key == "dialog_quantity" else ""
            entry = tk.Entry(frame,
                            width=15,
                            font=('Segoe UI', 9),
                            bg=DarkTheme.COLORS['bg_light'],
                            fg=DarkTheme.COLORS['text_white'])
            entry.insert(0, default)
            entry.pack(side='right')
            entries[key] = entry
        
        def save_detail():
            try:
                name = entries['dialog_name'].get()
                width = float(entries['dialog_width'].get())
                height = float(entries['dialog_height'].get())
                qty = int(entries['dialog_quantity'].get())
                
                if name and width > 0 and height > 0 and qty > 0:
                    # Додавання до таблиці
                    self.tech_details_tree.insert('', 'end', values=(
                        len(self.tech_details_tree.get_children()) + 1,
                        name,
                        f"{width}",
                        f"{height}",
                        qty
                    ))
                    dialog.destroy()
            except ValueError:
                self.show_message("Помилка", "Невірний формат даних!", "error")
        
        btn_frame = tk.Frame(dialog, bg=DarkTheme.COLORS['bg_medium'])
        btn_frame.pack(pady=15)
        
        tk.Button(btn_frame,
                 text="💾 Зберегти",
                 font=('Segoe UI', 9, 'bold'),
                 bg=DarkTheme.COLORS['success'],
                 fg=DarkTheme.COLORS['text_white'],
                 command=save_detail,
                 padx=15).pack(side='left', padx=10)
        
        tk.Button(btn_frame,
                 text="❌ Скасувати",
                 font=('Segoe UI', 9),
                 bg=DarkTheme.COLORS['error'],
                 fg=DarkTheme.COLORS['text_white'],
                 command=dialog.destroy,
                 padx=15).pack(side='left', padx=10)
    
    def delete_tech_detail(self):
        """Видалити деталь з технологічної карти"""
        selection = self.tech_details_tree.selection()
        if selection:
            for item in selection:
                self.tech_details_tree.delete(item)
    
    def create_tech_card(self):
        """Створити технологічну карту"""
        name = self.tech_name.get()
        code = self.tech_code.get()
        desc = self.tech_desc.get("1.0", tk.END).strip()
        
        if not name or not code:
            self.show_message("Помилка", "Введіть назву та код виробу!", "error")
            return
        
        # Збір деталей з таблиці
        details = []
        for item in self.tech_details_tree.get_children():
            values = self.tech_details_tree.item(item, 'values')
            detail = Detail(
                id=int(values[0]),
                name=values[1],
                width=float(values[2]),
                height=float(values[3]),
                quantity=int(values[4])
            )
            details.append(detail)
        
        if not details:
            self.show_message("Помилка", "Додайте хоча б одну деталь!", "error")
            return
        
        # Розрахунок матеріалів
        total_area = sum(d.width * d.height * d.quantity / 1000000 for d in details)
        material_cost = total_area * 450  # Приблизна вартість
        
        # Створення техкарти
        tech_card = TechCard(
            id=code,
            name=name,
            description=desc,
            details=details,
            total_time=len(details) * 30,  # Приблизний час
            total_cost=material_cost * 1.5,  # Приблизна вартість
            created_date=datetime.now().strftime("%Y-%m-%d %H:%M"),
            material_cost=material_cost
        )
        
        self.tech_cards.append(tech_card)
        
        # Оновлення списку техкарт
        self.update_tech_cards_list()
        
        # Оновлення комбобоксу в калькуляції
        self.update_calculation_combo()
        
        self.show_message("Успіх", f"Технологічна карта '{name}' створена!", "success")
        
        # Показати інформацію про створену картку
        self.view_tech_card_info(tech_card)
    
    def create_tech_card_from_cutting(self):
        """Створити технологічну карту з поточного розкрою"""
        if not self.current_cutting_plan:
            self.show_message("Помилка", "Спочатку виконайте розрахунок розкрою!", "error")
            return
        
        # Автоматичне заповнення полів
        self.tech_name.delete(0, tk.END)
        self.tech_name.insert(0, f"Виріб з розкрою {datetime.now().strftime('%d.%m')}")
        
        self.tech_code.delete(0, tk.END)
        self.tech_code.insert(0, f"CUT{datetime.now().strftime('%Y%m%d%H%M')}")
        
        self.tech_desc.delete("1.0", tk.END)
        self.tech_desc.insert("1.0", f"Автоматично створено з розкрою. Ефективність: {self.last_efficiency:.1f}%")
        
        # Очищення таблиці деталей
        for item in self.tech_details_tree.get_children():
            self.tech_details_tree.delete(item)
        
        # Додавання деталей з розкрою
        for i, detail in enumerate(self.details, 1):
            self.tech_details_tree.insert('', 'end', values=(
                i,
                detail.name,
                f"{detail.width}",
                f"{detail.height}",
                detail.quantity
            ))
        
        # Перехід на вкладку техкарт
        self.notebook.select(self.tab_tech)
        self.show_message("Інформація", "Поля заповнені з розкрою. Завершіть створення техкарти.", "info")
    
    def update_tech_cards_list(self):
        """Оновити список технологічних карт"""
        for item in self.tech_cards_tree.get_children():
            self.tech_cards_tree.delete(item)
        
        for card in self.tech_cards:
            total_parts = sum(d.quantity for d in card.details)
            self.tech_cards_tree.insert('', 'end', values=(
                card.id,
                card.name,
                total_parts,
                f"{card.total_cost:.2f}"
            ))
    
    def view_tech_card(self):
        """Переглянути вибрану технологічну карту"""
        selection = self.tech_cards_tree.selection()
        if not selection:
            self.show_message("Увага", "Виберіть технологічну карту!", "warning")
            return
        
        item = selection[0]
        card_id = self.tech_cards_tree.item(item, 'values')[0]
        
        # Пошук карти
        card = next((c for c in self.tech_cards if c.id == card_id), None)
        if card:
            self.view_tech_card_info(card)
    
    def view_tech_card_info(self, card):
        """Показати інформацію про технологічну карту"""
        info = f"""
{'='*70}
            ТЕХНОЛОГІЧНА КАРТА № {card.id}
{'='*70}

📌 НАЗВА: {card.name}
📅 ДАТА СТВОРЕННЯ: {card.created_date}
📝 ОПИС: {card.description}

{'='*70}
📦 ДЕТАЛІ ВИРОБУ:
{'='*70}
"""
        
        total_area = 0
        for detail in card.details:
            area = detail.width * detail.height * detail.quantity
            total_area += area
            info += f"\n🔸 {detail.name}:"
            info += f"\n   • Розмір: {detail.width} × {detail.height} мм"
            info += f"\n   • Кількість: {detail.quantity} шт."
            info += f"\n   • Площа: {area/1000000:.3f} м²"
            info += f"\n   {'─'*50}"
        
        info += f"""
\n📊 ПІДСУМКИ:
   • Загальна кількість деталей: {sum(d.quantity for d in card.details)} шт.
   • Загальна площа матеріалу: {total_area/1000000:.3f} м²
   • Вартість матеріалів: {card.material_cost:.2f} грн
   • Загальний час виготовлення: {card.total_time:.1f} хв
   • Загальна вартість: {card.total_cost:.2f} грн

{'='*70}
💡 РЕКОМЕНДАЦІЇ:
   • Приблизний час виготовлення: {card.total_time/60:.1f} год
   • Середня вартість деталі: {card.total_cost/sum(d.quantity for d in card.details) if sum(d.quantity for d in card.details) > 0 else 0:.2f} грн

{'='*70}
"""
        
        self.tech_card_info.delete(1.0, tk.END)
        self.tech_card_info.insert(1.0, info)
    
    def edit_tech_card(self):
        """Редагувати технологічну карту"""
        self.show_message("Інформація", "Функція редагування в розробці", "info")
    
    def delete_tech_card(self):
        """Видалити технологічну карту"""
        selection = self.tech_cards_tree.selection()
        if not selection:
            self.show_message("Увага", "Виберіть технологічну карту!", "warning")
            return
        
        if messagebox.askyesno("Підтвердження", "Видалити вибрану технологічну карту?"):
            for item in selection:
                card_id = self.tech_cards_tree.item(item, 'values')[0]
                self.tech_cards = [c for c in self.tech_cards if c.id != card_id]
                self.tech_cards_tree.delete(item)
            
            self.update_calculation_combo()
            self.show_message("Інформація", "Технологічна карта видалена", "info")
    
    def export_tech_card(self):
        """Експортувати технологічну карту"""
        selection = self.tech_cards_tree.selection()
        if not selection:
            self.show_message("Увага", "Виберіть технологічну карту!", "warning")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfile=f"tech_card_{datetime.now().strftime('%Y%m%d')}.txt"
        )
        
        if filename:
            item = selection[0]
            card_id = self.tech_cards_tree.item(item, 'values')[0]
            card = next((c for c in self.tech_cards if c.id == card_id), None)
            
            if card:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(self.tech_card_info.get(1.0, tk.END))
                self.show_message("Успіх", f"Технологічна карта експортована: {filename}", "success")
    
    # ============================================================================
    # КАЛЬКУЛЯЦІЯ ВАРТОСТІ
    # ============================================================================
    
    def calculate_cost(self):
        """Розрахувати собівартість"""
        try:
            # Отримання даних з полів
            dsp_price = float(self.calc_dsp_price.get())
            edge_price = float(self.calc_edge_price.get())
            hardware_price = float(self.calc_hardware_price.get())
            paint_price = float(self.calc_paint_price.get())
            other_materials = float(self.calc_other_materials.get())
            
            cutting_rate = float(self.calc_cutting_rate.get())
            edging_rate = float(self.calc_edging_rate.get())
            drilling_rate = float(self.calc_drilling_rate.get())
            assembly_rate = float(self.calc_assembly_rate.get())
            
            overhead = float(self.calc_overhead.get()) / 100
            profit = float(self.calc_profit.get()) / 100
            vat = float(self.calc_vat.get()) / 100
            
            # Отримання вибраної техкарти
            card_id = self.calc_tech_card_var.get()
            if not card_id:
                self.show_message("Помилка", "Оберіть технологічну карту!", "error")
                return
            
            # Знаходимо карту (формат: "ID - Назва" або просто ID)
            if ' - ' in card_id:
                card_id_only = card_id.split(' - ')[0]
            else:
                card_id_only = card_id
            
            card = next((c for c in self.tech_cards if c.id == card_id_only), None)
            if not card:
                self.show_message("Помилка", "Технологічна карта не знайдена!", "error")
                return
            
            # Розрахунок матеріалів
            total_area = sum(d.width * d.height * d.quantity / 1000000 for d in card.details)
            material_cost = (
                total_area * dsp_price +  # ДСП
                total_area * 4 * edge_price +  # Кромка
                hardware_price +  # Фурнітура
                total_area * paint_price +  # Фарба
                other_materials  # Інші матеріали
            )
            
            # Розрахунок робіт (спрощений)
            work_cost = (
                total_area * cutting_rate / 4 +  # Розкрій
                total_area * 4 * edging_rate / 10 +  # Кромкування
                len(card.details) * drilling_rate / 2 +  # Свердління
                len(card.details) * assembly_rate / 3  # Складання
            )
            
            # Загальна собівартість
            direct_cost = material_cost + work_cost
            overhead_cost = direct_cost * overhead
            cost_before_profit = direct_cost + overhead_cost
            profit_value = cost_before_profit * profit
            price_before_vat = cost_before_profit + profit_value
            vat_value = price_before_vat * vat
            final_price = price_before_vat + vat_value
            
            # Оновлення техкарти
            card.total_cost = final_price
            card.material_cost = material_cost
            
            # Побудова графіка
            self.update_cost_chart(material_cost, work_cost, overhead_cost, profit_value, vat_value)
            
            # Вивід результатів
            self.show_calculation_results(card, material_cost, work_cost, overhead_cost, 
                                        profit_value, vat_value, final_price,
                                        dsp_price, edge_price, cutting_rate, edging_rate, assembly_rate)
            
            self.show_message("Успіх", f"Собівартість розрахована: {final_price:.2f} грн", "success")
            
        except ValueError as e:
            self.show_message("Помилка", "Невірний формат даних у полях вводу!", "error")
            print(f"Помилка калькуляції: {e}")
        except Exception as e:
            self.show_message("Помилка", f"Помилка розрахунку: {str(e)}", "error")
            print(f"Загальна помилка калькуляції: {e}")
    
    def update_cost_chart(self, material_cost, work_cost, overhead_cost, profit_value, vat_value):
        """Оновити графік структури вартості"""
        self.calc_ax.clear()
        
        labels = ['Матеріали', 'Робота', 'Накладні', 'Прибуток', 'ПДВ']
        values = [material_cost, work_cost, overhead_cost, profit_value, vat_value]
        colors = ['#8B0000', '#006400', '#00008B', '#FFD700', '#4B0082']
        
        bars = self.calc_ax.bar(labels, values, color=colors, edgecolor='white')
        
        # Додавання значень на стовпці
        for bar, value in zip(bars, values):
            height = bar.get_height()
            self.calc_ax.text(bar.get_x() + bar.get_width()/2., height + max(values)*0.01,
                            f'{value:,.0f} грн', ha='center', va='bottom', fontsize=8, fontweight='bold')
        
        self.calc_ax.set_ylabel('Вартість (грн)', fontweight='bold')
        self.calc_ax.set_title('СТРУКТУРА СОБІВАРТОСТІ', fontsize=12, fontweight='bold', pad=15)
        self.calc_ax.grid(True, alpha=0.2, axis='y')
        
        self.calc_canvas.draw()
    
    def show_calculation_results(self, card, material_cost, work_cost, overhead_cost, 
                               profit_value, vat_value, final_price,
                               dsp_price, edge_price, cutting_rate, edging_rate, assembly_rate):
        """Показати результати розрахунку"""
        result_text = f"""
{'='*70}
             РОЗРАХУНОК СОБІВАРТОСТІ
{'='*70}

📌 ТЕХНОЛОГІЧНА КАРТА: {card.name} (№{card.id})
📅 ДАТА РОЗРАХУНКУ: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

{'='*70}
📊 ВХІДНІ ДАНІ:
{'='*70}
• Загальна площа матеріалу: {sum(d.width * d.height * d.quantity / 1000000 for d in card.details):.3f} м²
• Кількість деталей: {sum(d.quantity for d in card.details)} шт.
• Кількість типів деталей: {len(card.details)} видів

{'='*70}
💰 ДЕТАЛЬНИЙ РОЗРАХУНОК:
{'='*70}

1. МАТЕРІАЛИ:
   • ДСП: {material_cost:.2f} грн
     - Площа: {sum(d.width * d.height * d.quantity / 1000000 for d in card.details):.3f} м²
     - Вартість: {dsp_price} грн/м²

2. РОБОТА:
   • Виробничі операції: {work_cost:.2f} грн
     - Розкрій: {cutting_rate} грн/год
     - Кромкування: {edging_rate} грн/год
     - Складання: {assembly_rate} грн/год

3. НАКЛАДНІ ВИТРАТИ ({self.calc_overhead.get()}%):
   • Сума: {overhead_cost:.2f} грн

4. ПРИБУТОК ({self.calc_profit.get()}%):
   • Сума: {profit_value:.2f} грн

5. ПДВ ({self.calc_vat.get()}%):
   • Сума: {vat_value:.2f} грн

{'='*70}
🏷️ ПІДСУМКОВА ВАРТІСТЬ:
{'='*70}
• Собівартість (без ПДВ): {final_price - vat_value:.2f} грн
• ПДВ: {vat_value:.2f} грн
• ЗАГАЛЬНА ВАРТІСТЬ: {final_price:.2f} грн

📈 ЦІНОУТВОРЕННЯ:
• Вартість однієї деталі: {final_price/sum(d.quantity for d in card.details) if sum(d.quantity for d in card.details) > 0 else 0:.2f} грн
• Вартість за м²: {final_price/sum(d.width * d.height * d.quantity / 1000000 for d in card.details):.2f} грн/м²

{'='*70}
💡 РЕКОМЕНДАЦІЇ:
• Оптимальна ціна продажу: {final_price * 1.2:.2f} грн
• Мінімальна націнка: 20%
• Очікуваний прибуток: {profit_value:.2f} грн ({self.calc_profit.get()}%)

{'='*70}
"""
        
        self.calc_results_text.delete(1.0, tk.END)
        self.calc_results_text.insert(1.0, result_text)
    
    def update_calculation_combo(self):
        """Оновити комбобокс вибору техкарт для калькуляції"""
        values = [f"{card.id} - {card.name}" for card in self.tech_cards]
        self.calc_tech_card_combo['values'] = values
        if values:
            self.calc_tech_card_combo.current(0)
    
    # ============================================================================
    # ЗВІТИ
    # ============================================================================
    
    def generate_cutting_report(self):
        """Згенерувати звіт по розкрою"""
        if not hasattr(self, 'last_efficiency') or self.last_efficiency == 0:
            self.show_message("Помилка", "Спочатку виконайте розрахунок розкрою!", "error")
            return
        
        report = f"""
{'='*70}
              ЗВІТ ПРО РОЗКРОЙ ДСП
{'='*70}

📅 Дата формування: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

📊 ОСНОВНІ ПОКАЗНИКИ:
• Ефективність розкрою: {self.last_efficiency:.1f}%
• Кількість деталей: {len(self.details)} видів
• Загальна кількість: {sum(d.quantity for d in self.details)} шт.
• Відходи: {100 - self.last_efficiency:.1f}%

📈 АНАЛІЗ ЕФЕКТИВНОСТІ:
{'='*70}
"""
        
        if self.last_efficiency > 85:
            report += "⭐ Відмінна ефективність! Оптимізація не потрібна.\n"
        elif self.last_efficiency > 70:
            report += "✅ Задовільна ефективність. Можливі незначні покращення.\n"
        elif self.last_efficiency > 50:
            report += "⚠️ Середня ефективність. Рекомендована оптимізація.\n"
        else:
            report += "❌ Низька ефективність. Необхідна переробка конструкції.\n"
        
        report += f"\n💡 РЕКОМЕНДАЦІЇ:\n"
        report += "1. Використовуйте стандартні розміри листів\n"
        report += "2. Комбінуйте дрібні деталі з великими\n"
        report += "3. Враховуйте технологічні відступи при розкрої\n"
        
        report += f"\n{'='*70}\n"
        
        self.report_text.delete(1.0, tk.END)
        self.report_text.insert(1.0, report)
        self.notebook.select(self.tab_reports)
    
    def generate_tech_report(self):
        """Згенерувати звіт по технологічним картам"""
        if not self.tech_cards:
            self.show_message("Помилка", "Немає технологічних карт!", "error")
            return
        
        report = f"""
{'='*70}
         ЗВІТ ПРО ТЕХНОЛОГІЧНІ КАРТИ
{'='*70}

📅 Дата формування: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
📊 Загальна статистика:
• Кількість техкарт: {len(self.tech_cards)}
• Загальна кількість деталей: {sum(sum(d.quantity for d in card.details) for card in self.tech_cards)} шт.
• Середня кількість деталей на карту: {sum(sum(d.quantity for d in card.details) for card in self.tech_cards)/len(self.tech_cards):.1f} шт.

{'='*70}
📋 СПИСОК ТЕХНОЛОГІЧНИХ КАРТ:
{'='*70}
"""
        
        for i, card in enumerate(self.tech_cards, 1):
            total_parts = sum(d.quantity for d in card.details)
            total_area = sum(d.width * d.height * d.quantity / 1000000 for d in card.details)
            
            report += f"\n{i}. {card.name} (№{card.id}):"
            report += f"\n   • Деталей: {total_parts} шт."
            report += f"\n   • Площа матеріалу: {total_area:.3f} м²"
            report += f"\n   • Вартість: {card.total_cost:.2f} грн"
            report += f"\n   {'─'*50}"
        
        report += f"\n\n📊 АНАЛІЗ:\n"
        if self.tech_cards:
            max_card = max(self.tech_cards, key=lambda c: sum(d.quantity for d in c.details))
            min_card = min(self.tech_cards, key=lambda c: sum(d.quantity for d in c.details))
            report += f"• Найскладніший виріб: {max_card.name} ({sum(d.quantity for d in max_card.details)} деталей)\n"
            report += f"• Найпростіший виріб: {min_card.name} ({sum(d.quantity for d in min_card.details)} деталей)\n"
            report += f"• Середня вартість виробу: {sum(c.total_cost for c in self.tech_cards)/len(self.tech_cards):.2f} грн\n"
        
        report += f"\n{'='*70}\n"
        
        self.report_text.delete(1.0, tk.END)
        self.report_text.insert(1.0, report)
        self.notebook.select(self.tab_reports)
    
    def generate_financial_report(self):
        """Згенерувати фінансовий звіт"""
        if not self.tech_cards:
            self.show_message("Помилка", "Немає даних для звіту!", "error")
            return
        
        total_cost = sum(card.total_cost for card in self.tech_cards)
        avg_cost = total_cost / len(self.tech_cards) if self.tech_cards else 0
        
        report = f"""
{'='*70}
             ФІНАНСОВИЙ ЗВІТ
{'='*70}

📅 Період: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

💰 ФІНАНСОВІ ПОКАЗНИКИ:
{'='*70}
• Загальна вартість виробів: {total_cost:.2f} грн
• Середня вартість виробу: {avg_cost:.2f} грн
• Кількість виробів: {len(self.tech_cards)} шт.

📈 АНАЛІЗ РЕНТАБЕЛЬНОСТІ:
{'='*70}
"""
        
        # Простий аналіз
        if avg_cost > 1000:
            report += "• Високовартісні вироби\n"
            report += "• Потенційно висока рентабельність\n"
        elif avg_cost > 500:
            report += "• Середньовартісні вироби\n"
            report += "• Стандартна рентабельність\n"
        else:
            report += "• Низьковартісні вироби\n"
            report += "• Низька рентабельність, високі обсяги\n"
        
        report += f"\n💡 РЕКОМЕНДАЦІЇ:\n"
        report += "1. Оптимізуйте витрати на матеріали\n"
        report += "2. Автоматизуйте процеси для зниження вартості робіт\n"
        report += "3. Моніторіть ринкові ціни на матеріали\n"
        
        report += f"\n{'='*70}\n"
        
        self.report_text.delete(1.0, tk.END)
        self.report_text.insert(1.0, report)
        self.notebook.select(self.tab_reports)
    
    # ============================================================================
    # ДОПОМІЖНІ ФУНКЦІЇ
    # ============================================================================
    
    def update_time(self):
        """Оновити час у заголовку"""
        current_time = datetime.now().strftime("%H:%M:%S")
        self.time_label.config(text=f"🕒 {current_time}")
        self.root.after(1000, self.update_time)
    
    def update_detail_count(self):
        """Оновити лічильник деталей"""
        total = sum(d.quantity for d in self.details)
        self.detail_count_var.set(f"Деталей: {total} шт.")
    
    def save_cutting_plan(self):
        """Зберегти план розкрою"""
        if not hasattr(self, 'last_efficiency') or self.last_efficiency == 0:
            self.show_message("Помилка", "Спочатку виконайте розрахунок!", "error")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialfile=f"cutting_plan_{datetime.now().strftime('%Y%m%d_%H%M')}.json"
        )
        
        if filename:
            data = {
                'sheet': asdict(self.current_sheet),
                'details': [asdict(d) for d in self.details],
                'efficiency': self.last_efficiency,
                'timestamp': datetime.now().isoformat()
            }
            
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                self.show_message("Успіх", f"План збережено!", "success")
            except Exception as e:
                self.show_message("Помилка", f"Помилка збереження: {str(e)}", "error")
    
    def export_image(self):
        """Експортувати зображення"""
        if not hasattr(self, 'fig'):
            self.show_message("Помилка", "Немає зображення для експорту!", "error")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg")],
            initialfile=f"cutting_plan_{datetime.now().strftime('%Y%m%d')}.png"
        )
        
        if filename:
            try:
                self.fig.savefig(filename, dpi=300, bbox_inches='tight')
                self.show_message("Успіх", f"Зображення збережено!", "success")
            except Exception as e:
                self.show_message("Помилка", f"Помилка експорту: {str(e)}", "error")
    
    def export_report(self):
        """Експортувати звіт"""
        if not hasattr(self, 'last_efficiency') or self.last_efficiency == 0:
            self.show_message("Помилка", "Немає даних для звіту!", "error")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfile=f"report_{datetime.now().strftime('%Y%m%d')}.txt"
        )
        
        if filename:
            try:
                report = self.result_text.get(1.0, tk.END)
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(report)
                self.show_message("Успіх", f"Звіт експортовано!", "success")
            except Exception as e:
                self.show_message("Помилка", f"Помилка експорту: {str(e)}", "error")
    
    def show_message(self, title, message, msg_type="info"):
        """Показати повідомлення"""
        # Оновлення статусу
        icons = {
            "info": "ℹ️",
            "success": "✅",
            "warning": "⚠️",
            "error": "❌"
        }
        
        icon = icons.get(msg_type, "ℹ️")
        self.status_var.set(f"{icon} {message}")
        
        # Зміна кольору на короткий час
        colors = {
            "info": DarkTheme.COLORS['text_white'],
            "success": DarkTheme.COLORS['success'],
            "warning": DarkTheme.COLORS['warning'],
            "error": DarkTheme.COLORS['error']
        }
        
        color = colors.get(msg_type, DarkTheme.COLORS['text_white'])
        original_color = self.status_label.cget('fg')
        self.status_label.config(fg=color)
        
        # Повернення до оригінального кольору через 3 секунди
        self.root.after(3000, lambda: self.status_label.config(fg=original_color))
        
        # Показ messagebox для важливих повідомлень
        if msg_type in ["error", "warning"]:
            if msg_type == "error":
                messagebox.showerror(title, message)
            else:
                messagebox.showwarning(title, message)
    
    def load_data(self):
        """Завантажити дані"""
        try:
            # Завантаження техкарт
            if os.path.exists('data/tech_cards.json'):
                with open('data/tech_cards.json', 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.tech_cards = [TechCard(**card) for card in data]
        except Exception as e:
            print(f"Помилка завантаження даних: {e}")
            self.tech_cards = []
        
        # Оновлення інтерфейсу
        self.update_tech_cards_list()
        self.update_calculation_combo()
        
        self.show_message("Інформація", "Система завантажена та готова до роботи", "success")
    
    def save_data(self):
        """Зберегти дані"""
        try:
            # Збереження техкарт
            with open('data/tech_cards.json', 'w', encoding='utf-8') as f:
                json.dump([asdict(card) for card in self.tech_cards], 
                         f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Помилка збереження: {e}")
    
    def run(self):
        """Запустити програму"""
        # Обробник закриття
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Запуск головного циклу
        self.root.mainloop()
    
    def on_close(self):
        """Обробник закриття програми"""
        self.save_data()
        self.root.destroy()

# ============================================================================
# ЗАПУСК ПРОГРАМИ
# ============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("🎯 DSP PRODUCTION SYSTEM v1.0")
    print("📁 Розкрій ДСП + Технологічні карти + Калькуляція вартості")
    print("🎨 Темна тема з бордовими акцентами")
    print("=" * 60)
    
    app = DSPProductionSystem()
    app.run()