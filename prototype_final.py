import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3
import hashlib
from datetime import datetime, timedelta
import os
import winsound
import threading
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
from PIL import Image, ImageTk
import json
import re
import smtplib
from email.mime.text import MIMEText
import random
import string

# Расширенная цветовая палитра
COLORS = {
    'dark': {
        'primary': '#2D1B40',
        'secondary': '#4A2C68',
        'accent': '#00C897',
        'light_accent': '#6FE3B5',
        'background': '#1E122F',
        'card_bg': '#2D1B40',
        'text_primary': '#FFFFFF',
        'text_secondary': '#B3B3B3',
        'border': '#4A2C68',
        'success': '#00C897',
        'error': '#FF5555',
        'warning': '#FFAA00',
        'info': '#6FE3B5',
        'hover': '#3D2960',
        'gradient_start': '#2D1B40',
        'gradient_end': '#1E122F'
    },
    'light': {
        'primary': '#E6E6FA',
        'secondary': '#D8BFD8',
        'accent': '#00C897',
        'light_accent': '#6FE3B5',
        'background': '#F8F8FF',
        'card_bg': '#FFFFFF',
        'text_primary': '#000000',
        'text_secondary': '#666666',
        'border': '#D8BFD8',
        'success': '#00C897',
        'error': '#FF5555',
        'warning': '#FFAA00',
        'info': '#6FE3B5',
        'hover': '#F0F0FF',
        'gradient_start': '#E6E6FA',
        'gradient_end': '#F8F8FF'
    }
}

class ModernStyle:
    def __init__(self, root, theme='dark'):
        self.root = root
        self.theme = theme
        self.colors = COLORS[theme]
        self.style = ttk.Style()
        self.configure_styles()

    def configure_styles(self):
        self.style.theme_use('clam')
        self.style.configure('Modern.TButton',
                           font=('Segoe UI', 11, 'bold'),
                           padding=(15, 10),
                           background=self.colors['primary'],
                           foreground=self.colors['text_primary'],
                           borderwidth=0,
                           focusthickness=3,
                           focuscolor=self.colors['accent'])
        self.style.map('Modern.TButton',
                      background=[('active', self.colors['secondary']),
                                ('pressed', self.colors['accent'])],
                      foreground=[('active', self.colors['text_primary'])])
        self.style.configure('Accent.TButton',
                           font=('Segoe UI', 11, 'bold'),
                           padding=(15, 10),
                           background=self.colors['accent'],
                           foreground=self.colors['text_primary'],
                           borderwidth=0)
        self.style.map('Accent.TButton',
                      background=[('active', self.colors['light_accent'])])
        self.style.configure('Modern.TEntry',
                           font=('Segoe UI', 12),
                           padding=10,
                           fieldbackground=self.colors['card_bg'],
                           foreground=self.colors['text_primary'],
                           bordercolor=self.colors['border'],
                           lightcolor=self.colors['border'])
        self.style.configure('Modern.TLabel',
                           font=('Segoe UI', 11),
                           background=self.colors['background'],
                           foreground=self.colors['text_primary'])
        self.style.configure('Header.TLabel',
                           font=('Segoe UI', 20, 'bold'),
                           background=self.colors['background'],
                           foreground=self.colors['text_primary'])
        self.style.configure('Treeview',
                           font=('Segoe UI', 10),
                           background=self.colors['card_bg'],
                           foreground=self.colors['text_primary'],
                           fieldbackground=self.colors['card_bg'],
                           rowheight=32)
        self.style.configure('Treeview.Heading',
                           font=('Segoe UI', 11, 'bold'),
                           background=self.colors['secondary'],
                           foreground=self.colors['text_primary'],
                           padding=8)
        self.style.map('Treeview',
                      background=[('selected', self.colors['accent'])],
                      foreground=[('selected', self.colors['text_primary'])])

class ResponsiveFrame(tk.Frame):
    def __init__(self, parent, bg_color, **kwargs):
        super().__init__(parent, bg=bg_color, **kwargs)
        self.bg_color = bg_color
        self.bind('<Configure>', self.on_resize)
        self.widgets = []

    def add_widget(self, widget, min_width=100, min_height=50):
        self.widgets.append({
            'widget': widget,
            'min_width': min_width,
            'min_height': min_height
        })

    def on_resize(self, event):
        if event.width > 0 and event.height > 0:
            self.update_widgets(event.width, event.height)

    def update_widgets(self, width, height):
        pass

class Card(tk.Frame):
    def __init__(self, parent, width=300, height=200, padding=20, colors=None, **kwargs):
        self.colors = colors if colors else COLORS['dark']
        super().__init__(parent,
                        bg=self.colors['card_bg'],
                        highlightbackground=self.colors['border'],
                        highlightthickness=1,
                        bd=0,
                        **kwargs)
        self.pack_propagate(False)
        self.config(width=width, height=height)
        self.inner_frame = tk.Frame(self, bg=self.colors['card_bg'])
        self.inner_frame.pack(fill="both", expand=True, padx=padding, pady=padding)
        # Hover-эффект удалён из-за проблем совместимости

    # Удалены on_enter/on_leave

class NotificationManager:
    def __init__(self, root, colors):
        self.root = root
        self.colors = colors
        self.notifications = []

    def show_notification(self, message, notification_type="info", duration=3000):
        try:
            notification = tk.Toplevel(self.root)
            notification.wm_overrideredirect(True)
            notification.configure(bg=self.colors['card_bg'])
            x = self.root.winfo_x() + 50
            y = self.root.winfo_y() + 50
            notification.geometry(f"+{x}+{y}")
            if notification_type == "success":
                color = self.colors['success']
            elif notification_type == "error":
                color = self.colors['error']
            elif notification_type == "warning":
                color = self.colors['warning']
            else:
                color = self.colors['info']
            frame = tk.Frame(notification, bg=color, padx=2, pady=2)
            frame.pack(fill="both", expand=True)
            inner_frame = tk.Frame(frame, bg=self.colors['card_bg'], padx=15, pady=10)
            inner_frame.pack(fill="both", expand=True)
            message_label = tk.Label(inner_frame,
                                   text=message,
                                   font=("Segoe UI", 10),
                                   bg=self.colors['card_bg'],
                                   fg=self.colors['text_primary'])
            message_label.pack()
            notification.attributes('-alpha', 0)
            self.fade_in(notification)
            notification.after(duration, lambda: self.fade_out(notification))
        except Exception as e:
            print(f"Ошибка показа уведомления: {e}")

    def fade_in(self, window, alpha=0):
        if alpha < 1:
            alpha += 0.1
            window.attributes('-alpha', alpha)
            window.after(20, lambda: self.fade_in(window, alpha))

    def fade_out(self, window, alpha=1):
        if alpha > 0:
            alpha -= 0.1
            window.attributes('-alpha', alpha)
            window.after(20, lambda: self.fade_out(window, alpha))
        else:
            try:
                window.destroy()
            except:
                pass

class EmailService:
    @staticmethod
    def send_email(to_email, subject, message):
        try:
            print(f"Отправка email на {to_email}")
            print(f"Тема: {subject}")
            print(f"Сообщение: {message}")
            return True
        except Exception as e:
            print(f"Ошибка отправки email: {e}")
            return False

class AnalyticsEngine:
    def __init__(self, user_id):
        self.user_id = user_id

    def get_transaction_data(self, period='month', transaction_type='spending'):
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        if transaction_type == 'spending':
            amount_condition = 'amount < 0'
            table_condition = 'sender_id=?'
        else:
            amount_condition = 'amount > 0'
            table_condition = 'sender_id=?'

        if period == 'week':
            cursor.execute(f'''
                SELECT DATE(timestamp), SUM(amount) 
                FROM transactions 
                WHERE {table_condition} AND {amount_condition} AND timestamp >= date('now', '-7 days')
                GROUP BY DATE(timestamp)
                ORDER BY DATE(timestamp)
            ''', (self.user_id,))
        elif period == 'month':
            cursor.execute(f'''
                SELECT DATE(timestamp), SUM(amount)
                FROM transactions 
                WHERE {table_condition} AND {amount_condition} AND timestamp >= date('now', '-30 days')
                GROUP BY DATE(timestamp)
                ORDER BY DATE(timestamp)
            ''', (self.user_id,))
        else:
            cursor.execute(f'''
                SELECT strftime('%Y-%m', timestamp), SUM(amount)
                FROM transactions 
                WHERE {table_condition} AND {amount_condition} AND timestamp >= date('now', '-365 days')
                GROUP BY strftime('%Y-%m', timestamp)
                ORDER BY strftime('%Y-%m', timestamp)
            ''', (self.user_id,))
        data = cursor.fetchall()
        conn.close()
        return data

    def create_spending_chart(self, period='month'):
        data = self.get_transaction_data(period, 'spending')
        if not data:
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.text(0.5, 0.5, 'Нет данных о расходах за выбранный период',
                   ha='center', va='center', transform=ax.transAxes, fontsize=14)
            ax.set_title(f'График расходов за {self.get_period_name(period)}',
                        fontsize=14, fontweight='bold', pad=20)
            ax.set_facecolor('#f8f9fa')
            fig.patch.set_facecolor('#ffffff')
            return fig
        dates = [item[0] for item in data]
        amounts = [abs(item[1]) for item in data]
        fig, ax = plt.subplots(figsize=(10, 6))
        if period == 'year':
            ax.plot(dates, amounts, marker='o', linewidth=2, markersize=6, color='#FF6B6B')
            ax.fill_between(dates, amounts, alpha=0.3, color='#FF6B6B')
        else:
            bars = ax.bar(dates, amounts, color='#FF6B6B', alpha=0.8)
            if amounts and max(amounts) > 0:
                for bar, amount in zip(bars, amounts):
                    height = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2., height + max(amounts)*0.01,
                           f'{amount:.0f}', ha='center', va='bottom', fontsize=9)
        ax.set_title(f'График расходов за {self.get_period_name(period)}',
                    fontsize=14, fontweight='bold', pad=20)
        ax.set_xlabel('Период', fontsize=12)
        ax.set_ylabel('Сумма расходов (руб)', fontsize=12)
        ax.grid(True, alpha=0.3)
        ax.set_facecolor('#f8f9fa')
        fig.patch.set_facecolor('#ffffff')
        if len(dates) > 5:
            plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        return fig

    def create_income_chart(self, period='month'):
        data = self.get_transaction_data(period, 'income')
        if not data:
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.text(0.5, 0.5, 'Нет данных о поступлениях за выбранный период',
                   ha='center', va='center', transform=ax.transAxes, fontsize=14)
            ax.set_title(f'График поступлений за {self.get_period_name(period)}',
                        fontsize=14, fontweight='bold', pad=20)
            ax.set_facecolor('#f8f9fa')
            fig.patch.set_facecolor('#ffffff')
            return fig
        dates = [item[0] for item in data]
        amounts = [item[1] for item in data]
        fig, ax = plt.subplots(figsize=(10, 6))
        if period == 'year':
            ax.plot(dates, amounts, marker='o', linewidth=2, markersize=6, color='#4ECDC4')
            ax.fill_between(dates, amounts, alpha=0.3, color='#4ECDC4')
        else:
            bars = ax.bar(dates, amounts, color='#4ECDC4', alpha=0.8)
            if amounts and max(amounts) > 0:
                for bar, amount in zip(bars, amounts):
                    height = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2., height + max(amounts)*0.01,
                           f'{amount:.0f}', ha='center', va='bottom', fontsize=9)
        ax.set_title(f'График поступлений за {self.get_period_name(period)}',
                    fontsize=14, fontweight='bold', pad=20)
        ax.set_xlabel('Период', fontsize=12)
        ax.set_ylabel('Сумма поступлений (руб)', fontsize=12)
        ax.grid(True, alpha=0.3)
        ax.set_facecolor('#f8f9fa')
        fig.patch.set_facecolor('#ffffff')
        if len(dates) > 5:
            plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        return fig

    def create_comparison_chart(self, period='month'):
        spending_data = self.get_transaction_data(period, 'spending')
        income_data = self.get_transaction_data(period, 'income')
        all_dates = set()
        if spending_data:
            all_dates.update([item[0] for item in spending_data])
        if income_data:
            all_dates.update([item[0] for item in income_data])
        if not all_dates:
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.text(0.5, 0.5, 'Нет данных для сравнения за выбранный период',
                   ha='center', va='center', transform=ax.transAxes, fontsize=14)
            ax.set_title(f'Сравнение доходов и расходов за {self.get_period_name(period)}',
                        fontsize=14, fontweight='bold', pad=20)
            ax.set_facecolor('#f8f9fa')
            fig.patch.set_facecolor('#ffffff')
            return fig
        all_dates = sorted(list(all_dates))
        spending_dict = {item[0]: abs(item[1]) for item in spending_data}
        income_dict = {item[0]: item[1] for item in income_data}
        spending_amounts = [spending_dict.get(date, 0) for date in all_dates]
        income_amounts = [income_dict.get(date, 0) for date in all_dates]
        fig, ax = plt.subplots(figsize=(12, 6))
        bar_width = 0.35
        x_pos = np.arange(len(all_dates))
        bars1 = ax.bar(x_pos - bar_width/2, spending_amounts, bar_width,
                      label='Расходы', color='#FF6B6B', alpha=0.8)
        bars2 = ax.bar(x_pos + bar_width/2, income_amounts, bar_width,
                      label='Поступления', color='#4ECDC4', alpha=0.8)
        ax.set_title(f'Сравнение доходов и расходов за {self.get_period_name(period)}',
                    fontsize=14, fontweight='bold', pad=20)
        ax.set_xlabel('Период', fontsize=12)
        ax.set_ylabel('Сумма (руб)', fontsize=12)
        ax.set_xticks(x_pos)
        ax.set_xticklabels(all_dates)
        ax.legend()
        ax.grid(True, alpha=0.3)
        ax.set_facecolor('#f8f9fa')
        fig.patch.set_facecolor('#ffffff')
        if len(all_dates) > 5:
            plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        return fig

    def get_period_name(self, period):
        period_names = {'week': 'неделю', 'month': 'месяц', 'year': 'год'}
        return period_names.get(period, 'период')

class SecurityManager:
    def __init__(self, user_id):
        self.user_id = user_id

    def generate_2fa_code(self):
        return ''.join(random.choices(string.digits, k=6))

    def validate_password_strength(self, password):
        if len(password) < 8:
            return False, "Пароль должен содержать минимум 8 символов"
        if not re.search(r'[A-Z]', password):
            return False, "Пароль должен содержать хотя бы одну заглавную букву"
        if not re.search(r'[a-z]', password):
            return False, "Пароль должен содержать хотя бы одну строчную букву"
        if not re.search(r'\d', password):
            return False, "Пароль должен содержать хотя бы одну цифру"
        return True, "Пароль надежен"

def get_db_connection():
    conn = sqlite3.connect('user_data.db', timeout=30)
    conn.execute("PRAGMA busy_timeout = 30000")
    return conn

def execute_db_query(query, params=()):
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        result = cursor.fetchall()
        conn.commit()
        return result
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("EcoPay - Финансовое приложение")
        self.root.state('zoomed')
        self.center_window()
        try:
            self.root.iconbitmap('icon.ico')
        except tk.TclError:
            pass
        self.current_user = None
        self.current_theme = 'dark'
        self.admin_logged_in = False
        self.user_preferences = {}
        self.two_factor_enabled = False
        self.email_notifications = True
        self.sms_notifications = False
        self.create_db()
        self.style_manager = ModernStyle(self.root, self.current_theme)
        self.notification_manager = NotificationManager(self.root, self.style_manager.colors)
        self.security_manager = None
        self.load_preferences()
        self.main_frame = None
        self.show_login_screen()
        self.root.bind('<Configure>', self.on_window_resize)

    def get_transaction_type_display(self, trans_type):
        type_map = {'transfer': 'Перевод', 'receipt': 'Поступление', 'payment': 'Платеж', 'withdrawal': 'Снятие', 'deposit': 'Пополнение'}
        return type_map.get(trans_type, trans_type)

    def center_window(self):
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def on_window_resize(self, event):
        pass

    def load_preferences(self):
        try:
            if os.path.exists('preferences.json'):
                with open('preferences.json', 'r') as f:
                    self.user_preferences = json.load(f)
                    self.current_theme = self.user_preferences.get('theme', 'dark')
                    self.two_factor_enabled = self.user_preferences.get('two_factor', False)
                    self.email_notifications = self.user_preferences.get('email_notifications', True)
                    self.sms_notifications = self.user_preferences.get('sms_notifications', False)
        except:
            self.user_preferences = {}

    def save_preferences(self):
        try:
            self.user_preferences.update({
                'theme': self.current_theme,
                'two_factor': self.two_factor_enabled,
                'email_notifications': self.email_notifications,
                'sms_notifications': self.sms_notifications
            })
            with open('preferences.json', 'w') as f:
                json.dump(self.user_preferences, f)
        except:
            pass

    def create_db(self):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
        table_exists = cursor.fetchone()
        if table_exists:
            cursor.execute("PRAGMA table_info(users)")
            columns = [column[1] for column in cursor.fetchall()]
            for col in ['email', 'last_login', 'is_active', 'two_factor_enabled']:
                if col not in columns:
                    cursor.execute(f'ALTER TABLE users ADD COLUMN {col} TEXT DEFAULT ""' if col == 'email' else 
                                   f'ALTER TABLE users ADD COLUMN {col} INTEGER DEFAULT 0')
        else:
            cursor.execute('''
                CREATE TABLE users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    password TEXT NOT NULL,
                    phone TEXT,
                    email TEXT,
                    created DATATIME,
                    balance REAL DEFAULT 0.0,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    last_login TEXT,
                    is_active INTEGER DEFAULT 1,
                    two_factor_enabled INTEGER DEFAULT 0
                )
            ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL,
                receiver TEXT NOT NULL,
                sender_id INTEGER NOT NULL,
                transaction_type TEXT DEFAULT 'transfer',
                status TEXT DEFAULT 'completed',
                timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                description TEXT,
                FOREIGN KEY (sender_id) REFERENCES users (id)
            )
        ''')
        cursor.execute("PRAGMA table_info(transactions)")
        columns = [column[1] for column in cursor.fetchall()]
        if 'status' not in columns:
            cursor.execute('ALTER TABLE transactions ADD COLUMN status TEXT DEFAULT "completed"')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS savings_goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                goal_name TEXT NOT NULL,
                target_amount REAL NOT NULL,
                current_amount REAL DEFAULT 0.0,
                deadline TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                is_completed INTEGER DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        cursor.execute('SELECT * FROM users WHERE username="admin"')
        if not cursor.fetchone():
            admin_password = self.hash_password("admin123")
            cursor.execute('''
                INSERT INTO users (username, password, email, balance, is_active)
                VALUES (?, ?, ?, ?, ?)
            ''', ("admin", admin_password, "admin@ecopay.com", 10000.0, 1))
        conn.commit()
        conn.close()

    def hash_password(self, password):
        salt = "ecopay_salt_2025"
        return hashlib.sha256((password + salt).encode()).hexdigest()

    def validate_email(self, email):
        if not email:
            return True
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

    def validate_phone(self, phone):
        if not phone:
            return True
        pattern = r'^\+?[1-9]\d{1,14}$'
        return re.match(pattern, phone) is not None

    def log_transaction(self, amount, receiver, sender_id, transaction_type='transfer', description=''):
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            execute_db_query('''
                INSERT INTO transactions (amount, receiver, sender_id, transaction_type, description, timestamp, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (amount, receiver, sender_id, transaction_type, description, timestamp, 'completed'))
        except Exception as e:
            print(f"Ошибка логирования транзакции: {e}")

    def toggle_theme(self):
        self.current_theme = 'light' if self.current_theme == 'dark' else 'dark'
        self.style_manager = ModernStyle(self.root, self.current_theme)
        self.user_preferences['theme'] = self.current_theme
        self.save_preferences()
        if self.current_user:
            self.show_main_menu()
        else:
            self.show_login_screen()

    def clear_window(self):
        if self.main_frame:
            self.main_frame.destroy()
            self.main_frame = None
        # Удаляем только виджеты root'а, но не Toplevel-окна
        for widget in self.root.winfo_children():
            if widget != self.root:
                widget.destroy()

    def create_adaptive_card(self, parent, width=300, height=200, **kwargs):
        card = Card(parent, width=width, height=height, colors=self.style_manager.colors, **kwargs)
        return card, card.inner_frame

    # === ИСПРАВЛЕННЫЙ create_stat_card ===
    def create_stat_card(self, parent, value, title, icon, command):
        """Создание карточки статистики"""
        card = Card(parent, width=200, height=120, colors=self.style_manager.colors)
        icon_label = tk.Label(card.inner_frame,
                            text=icon,
                            font=("Segoe UI", 24),
                            bg=self.style_manager.colors['card_bg'],
                            fg=self.style_manager.colors['accent'])
        icon_label.pack(anchor="nw")
        value_label = tk.Label(card.inner_frame,
                             text=value,
                             font=("Segoe UI", 18, "bold"),
                             bg=self.style_manager.colors['card_bg'],
                             fg=self.style_manager.colors['text_primary'])
        value_label.pack(anchor="sw")
        title_label = tk.Label(card.inner_frame,
                             text=title,
                             font=("Segoe UI", 11),
                             bg=self.style_manager.colors['card_bg'],
                             fg=self.style_manager.colors['text_secondary'])
        title_label.pack(anchor="sw")
        # Исправлено замыкание
        bind_cmd = lambda e, cmd=command: cmd()
        card.bind("<Button-1>", bind_cmd)
        for child in list(card.winfo_children()) + list(card.inner_frame.winfo_children()):
            child.bind("<Button-1>", bind_cmd)
        return card

    # === УЛУЧШЕННЫЙ show_balance с исправленной логикой цветов ===
    def show_balance(self):
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        cursor.execute('SELECT balance FROM users WHERE id=?', (self.current_user['id'],))
        result = cursor.fetchone()
        balance = result[0] if result else 0.0
        cursor.execute('''
            SELECT amount, receiver, timestamp, description 
            FROM transactions 
            WHERE sender_id=? 
            ORDER BY timestamp DESC 
            LIMIT 5
        ''', (self.current_user['id'],))
        transactions = cursor.fetchall()
        conn.close()
        self.clear_window()
        self.main_frame = ResponsiveFrame(self.root, self.style_manager.colors['background'])
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        header = self.create_simple_header("Баланс и транзакции", self.show_main_menu)
        header.pack(fill="x", pady=(0, 20))
        content_frame = tk.Frame(self.main_frame, bg=self.style_manager.colors['background'])
        content_frame.pack(fill="both", expand=True)
        balance_card, balance_inner = self.create_adaptive_card(content_frame, width=300, height=150)
        balance_card.pack(pady=(0, 20))
        balance_label = tk.Label(balance_inner,
                               text="Текущий баланс",
                               font=("Segoe UI", 14),
                               bg=self.style_manager.colors['card_bg'],
                               fg=self.style_manager.colors['text_secondary'])
        balance_label.pack(anchor="nw")
        amount_label = tk.Label(balance_inner,
                              text=f"{balance:.2f} руб.",
                              font=("Segoe UI", 24, "bold"),
                              bg=self.style_manager.colors['card_bg'],
                              fg=self.style_manager.colors['accent'])
        amount_label.pack(anchor="nw", pady=(10, 0))
        transactions_card, transactions_inner = self.create_adaptive_card(content_frame, width=600, height=300)
        transactions_card.pack(fill="both", expand=True)
        transactions_label = tk.Label(transactions_inner,
                                    text="Последние транзакции",
                                    font=("Segoe UI", 16, "bold"),
                                    bg=self.style_manager.colors['card_bg'],
                                    fg=self.style_manager.colors['text_primary'])
        transactions_label.pack(anchor="nw", pady=(0, 10))
        if transactions:
            for amount, receiver, timestamp, description in transactions:
                transaction_frame = tk.Frame(transactions_inner, bg=self.style_manager.colors['card_bg'])
                transaction_frame.pack(fill="x", pady=5)
                # ИСПРАВЛЕНО:
                if amount < 0:
                    amount_text = f"{-amount:.2f}"
                    display_text = f"-{amount_text}"
                    amount_color = self.style_manager.colors['error']  # расход — красный
                else:
                    amount_text = f"{amount:.2f}"
                    display_text = f"+{amount_text}"
                    amount_color = self.style_manager.colors['success']  # доход — зелёный
                amount_label = tk.Label(transaction_frame,
                                      text=f"{display_text} руб.",
                                      font=("Segoe UI", 12, "bold"),
                                      bg=self.style_manager.colors['card_bg'],
                                      fg=amount_color)
                amount_label.pack(side="left", padx=(0, 10))
                receiver_label = tk.Label(transaction_frame,
                                       text=f"Для: {receiver}",
                                       font=("Segoe UI", 11),
                                       bg=self.style_manager.colors['card_bg'],
                                       fg=self.style_manager.colors['text_primary'])
                receiver_label.pack(side="left", padx=(0, 10))
                date_label = tk.Label(transaction_frame,
                                    text=timestamp[:10],
                                    font=("Segoe UI", 10),
                                    bg=self.style_manager.colors['card_bg'],
                                    fg=self.style_manager.colors['text_secondary'])
                date_label.pack(side="right")
        else:
            no_data_label = tk.Label(transactions_inner,
                                   text="Нет транзакций",
                                   font=("Segoe UI", 12),
                                   bg=self.style_manager.colors['card_bg'],
                                   fg=self.style_manager.colors['text_secondary'])
            no_data_label.pack(anchor="center", pady=20)

    # === ФУНКЦИИ ОБНОВЛЕНИЯ ГРАФИКОВ С ОСВОБОЖДЕНИЕМ ПАМЯТИ ===
    def update_analytics_chart(self, analytics, period="month"):
        for widget in self.chart_frame.winfo_children():
            if isinstance(widget, FigureCanvasTkAgg):
                plt.close(widget.figure)
            widget.destroy()
        analytics_type = self.analytics_type_var.get()
        if analytics_type == "spending":
            fig = analytics.create_spending_chart(period)
        elif analytics_type == "income":
            fig = analytics.create_income_chart(period)
        else:
            fig = analytics.create_comparison_chart(period)
        if fig:
            canvas = FigureCanvasTkAgg(fig, self.chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)
        else:
            no_data_label = tk.Label(self.chart_frame,
                               text="Нет данных для отображения",
                               font=("Segoe UI", 14),
                               bg=self.style_manager.colors['background'],
                               fg=self.style_manager.colors['text_secondary'])
            no_data_label.pack(anchor="center", pady=50)

    # === ОСТАЛЬНЫЙ КОД БЕЗ ИЗМЕНЕНИЙ ===
    # (остальные методы show_login_screen, register_user, show_main_menu и т.д. остались как в исходном файле)

    # ... [остальной код без изменений — он уже корректен] ...

    def show_login_screen(self):
        self.clear_window()
        self.main_frame = ResponsiveFrame(self.root, self.style_manager.colors['background'])
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        screen_width = self.root.winfo_screenwidth()
        card_width = min(500, screen_width - 100)
        card, inner_frame = self.create_adaptive_card(self.main_frame, width=card_width, height=600)
        card.place(relx=0.5, rely=0.5, anchor="center")
        title_label = tk.Label(inner_frame, 
                              text="EcoPay",
                              font=("Segoe UI", 32, "bold"),
                              bg=self.style_manager.colors['card_bg'],
                              fg=self.style_manager.colors['accent'])
        title_label.pack(pady=(0, 10))
        subtitle_label = tk.Label(inner_frame, 
                                 text="Ваш надежный финансовый партнер",
                                 font=("Segoe UI", 14),
                                 bg=self.style_manager.colors['card_bg'],
                                 fg=self.style_manager.colors['text_secondary'])
        subtitle_label.pack(pady=(0, 30))
        form_frame = tk.Frame(inner_frame, bg=self.style_manager.colors['card_bg'])
        form_frame.pack(fill="x", pady=20)
        fields = [
            ("Имя пользователя", "username", False),
            ("Пароль", "password", True)
        ]
        self.login_vars = {}
        for label_text, var_name, is_password in fields:
            field_frame = tk.Frame(form_frame, bg=self.style_manager.colors['card_bg'])
            field_frame.pack(fill="x", pady=12)
            field_label = tk.Label(field_frame, 
                                 text=label_text,
                                 font=("Segoe UI", 11),
                                 bg=self.style_manager.colors['card_bg'],
                                 fg=self.style_manager.colors['text_secondary'])
            field_label.pack(anchor="w")
            var = tk.StringVar()
            self.login_vars[var_name] = var
            entry = ttk.Entry(field_frame, 
                            textvariable=var,
                            show='*' if is_password else '',
                            font=("Segoe UI", 12))
            entry.pack(fill="x", pady=5)
            if var_name == "password":
                entry.bind('<Return>', lambda e: self.authenticate_user())
        login_button = ttk.Button(form_frame, 
                                 text="Войти в систему",
                                 style='Accent.TButton',
                                 command=self.authenticate_user)
        login_button.pack(fill="x", pady=20)
        options_frame = tk.Frame(inner_frame, bg=self.style_manager.colors['card_bg'])
        options_frame.pack(fill="x", pady=10)
        self.remember_var = tk.BooleanVar(value=self.user_preferences.get('remember_me', False))
        remember_check = tk.Checkbutton(options_frame,
                                      text="Запомнить меня",
                                      variable=self.remember_var,
                                      bg=self.style_manager.colors['card_bg'],
                                      fg=self.style_manager.colors['text_primary'],
                                      selectcolor=self.style_manager.colors['accent'],
                                      font=("Segoe UI", 10))
        remember_check.pack(anchor="w")
        if self.user_preferences.get('remember_me') and self.user_preferences.get('last_username'):
            self.login_vars["username"].set(self.user_preferences['last_username'])
        bottom_frame = tk.Frame(inner_frame, bg=self.style_manager.colors['card_bg'])
        bottom_frame.pack(fill="x", pady=20)
        buttons = [
            ("Создать аккаунт", self.show_register_screen),
            ("Забыли пароль?", self.show_forgot_password_screen),
            ("Тема", self.toggle_theme)
        ]
        for text, command in buttons:
            btn = ttk.Button(bottom_frame,
                           text=text,
                           style='Modern.TButton',
                           command=command)
            btn.pack(side="left", padx=5, fill="x", expand=True)

    def show_register_screen(self):
        self.clear_window()
        self.main_frame = ResponsiveFrame(self.root, self.style_manager.colors['background'])
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        card_width = min(500, screen_width - 100)
        card_height = min(700, screen_height - 100)
        card = Card(self.main_frame,
                width=card_width,
                height=card_height,
                colors=self.style_manager.colors)
        card.place(relx=0.5, rely=0.5, anchor="center")
        title_label = tk.Label(card.inner_frame,
                          text="Создание аккаунта",
                          font=("Segoe UI", 24, "bold"),
                          bg=self.style_manager.colors['card_bg'],
                          fg=self.style_manager.colors['text_primary'])
        title_label.pack(pady=(0, 10))
        subtitle_label = tk.Label(card.inner_frame,
                             text="Заполните форму для регистрации",
                             font=("Segoe UI", 14),
                             bg=self.style_manager.colors['card_bg'],
                             fg=self.style_manager.colors['text_secondary'])
        subtitle_label.pack(pady=(0, 20))
        scroll_canvas = tk.Canvas(card.inner_frame, bg=self.style_manager.colors['card_bg'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(card.inner_frame, orient="vertical", command=scroll_canvas.yview)
        scrollable_frame = tk.Frame(scroll_canvas, bg=self.style_manager.colors['card_bg'])
        scrollable_frame.bind(
            "<Configure>",
            lambda e: scroll_canvas.configure(scrollregion=scroll_canvas.bbox("all"))
        )
        scroll_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        scroll_canvas.configure(yscrollcommand=scrollbar.set)
        def _on_mousewheel(event):
            scroll_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        scroll_canvas.bind_all("<MouseWheel>", _on_mousewheel)
        scroll_canvas.pack(side="top", fill="both", expand=True, padx=10)
        scrollbar.pack(side="right", fill="y")
        fields = [
            ("Имя пользователя*", "username", False, "От 3 до 20 символов (только буквы и цифры)"),
            ("Электронная почта", "email", False, "Необязательно"),
            ("Номер телефона", "phone", False, "Необязательно"),
            ("Пароль*", "password", True, "Минимум 8 символов, заглавные и строчные буквы, цифры"),
            ("Подтверждение пароля*", "confirm_password", True, "Пароли должны совпадать")
        ]
        self.register_vars = {}
        self.password_strength_label = None
        for label_text, var_name, is_password, hint_text in fields:
            field_frame = tk.Frame(scrollable_frame, bg=self.style_manager.colors['card_bg'])
            field_frame.pack(fill="x", pady=8)
            field_label = tk.Label(field_frame,
                             text=label_text,
                             font=("Segoe UI", 11),
                             bg=self.style_manager.colors['card_bg'],
                             fg=self.style_manager.colors['text_secondary'])
            field_label.pack(anchor="w")
            var = tk.StringVar()
            self.register_vars[var_name] = var
            entry = ttk.Entry(field_frame,
                        textvariable=var,
                        show='*' if is_password else '',
                        font=("Segoe UI", 12))
            entry.pack(fill="x", pady=2)
            hint_label = tk.Label(field_frame,
                            text=hint_text,
                            font=("Segoe UI", 9),
                            bg=self.style_manager.colors['card_bg'],
                            fg=self.style_manager.colors['text_secondary'])
            hint_label.pack(anchor="w")
            if var_name == "password":
                entry.bind('<KeyRelease>', self.check_password_strength)
                strength_frame = tk.Frame(field_frame, bg=self.style_manager.colors['card_bg'])
                strength_frame.pack(fill="x", pady=2)
                self.password_strength_label = tk.Label(strength_frame,
                                                  text="",
                                                  font=("Segoe UI", 9),
                                                  bg=self.style_manager.colors['card_bg'])
                self.password_strength_label.pack(anchor="w")
            if var_name == "confirm_password":
                entry.bind('<Return>', lambda e: self.register_user())
        self.password_strength_bar = ttk.Progressbar(scrollable_frame,
                                               mode='determinate',
                                               maximum=100,
                                               length=400)
        self.password_strength_bar.pack(fill="x", pady=5)
        self.password_strength_bar.pack_forget()
        button_frame = tk.Frame(card.inner_frame, bg=self.style_manager.colors['card_bg'])
        button_frame.pack(side="bottom", fill="x", padx=10, pady=10)
        register_button = ttk.Button(button_frame,
                                text="Создать аккаунт",
                                style='Accent.TButton',
                                command=self.register_user)
        register_button.pack(fill="x", pady=(0, 10))
        back_button = ttk.Button(button_frame,
                            text="← Назад к входу",
                            style='Modern.TButton',
                            command=self.show_login_screen)
        back_button.pack(fill="x")

    def check_password_strength(self, event=None):
        password = self.register_vars["password"].get()
        if not password:
            if self.password_strength_label:
                self.password_strength_label.config(text="", fg=self.style_manager.colors['text_secondary'])
            self.password_strength_bar.pack_forget()
            return
        strength = 0
        feedback = []
        if len(password) >= 8:
            strength += 25
        else:
            feedback.append("минимум 8 символов")
        if re.search(r'[A-Z]', password):
            strength += 25
        else:
            feedback.append("заглавные буквы")
        if re.search(r'[a-z]', password):
            strength += 25
        else:
            feedback.append("строчные буквы")
        if re.search(r'\d', password):
            strength += 25
        else:
            feedback.append("цифры")
        if re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            strength = min(100, strength + 10)
        self.password_strength_bar.config(value=strength)
        self.password_strength_bar.pack(fill="x", pady=5)
        if strength < 50:
            color = self.style_manager.colors['error']
            text = f"Слабый пароль. Добавьте: {', '.join(feedback)}"
        elif strength < 75:
            color = self.style_manager.colors['warning']
            text = "Средний пароль"
        else:
            color = self.style_manager.colors['success']
            text = "Надежный пароль!"
        if self.password_strength_label:
            self.password_strength_label.config(text=text, fg=color)

    def register_user(self):
        username = self.register_vars["username"].get().strip()
        email = self.register_vars["email"].get().strip()
        phone = self.register_vars["phone"].get().strip()
        password = self.register_vars["password"].get()
        confirm_password = self.register_vars["confirm_password"].get()
        if not username or not password:
            self.notification_manager.show_notification("Заполните все обязательные поля", "error")
            return
        if password != confirm_password:
            self.notification_manager.show_notification("Пароли не совпадают", "error")
            return
        if len(username) < 3 or len(username) > 20:
            self.notification_manager.show_notification("Имя пользователя должно быть от 3 до 20 символов", "error")
            return
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            self.notification_manager.show_notification("Имя пользователя может содержать только буквы, цифры и подчеркивания", "error")
            return
        is_strong, password_feedback = self.validate_password_strength(password)
        if not is_strong:
            self.notification_manager.show_notification(password_feedback, "error")
            return
        if email and not self.validate_email(email):
            self.notification_manager.show_notification("Неверный формат email", "error")
            return
        if phone and not self.validate_phone(phone):
            self.notification_manager.show_notification("Неверный формат номера телефона", "error")
            return
        hashed_password = self.hash_password(password)
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        try:
            cursor.execute("PRAGMA table_info(users)")
            columns = [column[1] for column in cursor.fetchall()]
            if 'email' in columns:
                cursor.execute('''
                    INSERT INTO users (username, password, email, phone, balance, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (username, hashed_password, email, phone, 0.0, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            else:
                cursor.execute('''
                    INSERT INTO users (username, password, phone, balance, created_at)
                    VALUES (?, ?, ?, ?, ?)
                ''', (username, hashed_password, phone, 0.0, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            conn.commit()
            self.notification_manager.show_notification(
                f"Аккаунт {username} успешно создан! Теперь вы можете войти в систему.", 
                "success"
            )
            self.current_user = {"id": cursor.lastrowid, "username": username}
            self.security_manager = SecurityManager(self.current_user['id'])
            self.show_main_menu()
        except sqlite3.IntegrityError:
            self.notification_manager.show_notification("Пользователь с таким именем уже существует", "error")
        except Exception as e:
            self.notification_manager.show_notification(f"Ошибка при регистрации: {str(e)}", "error")
        finally:
            conn.close()

    def authenticate_user(self):
        username = self.login_vars["username"].get()
        password = self.login_vars["password"].get()
        if not username or not password:
            self.notification_manager.show_notification("Заполните все поля", "error")
            return
        hashed = self.hash_password(password)
        try:
            result = execute_db_query(
                'SELECT id, username, is_active, two_factor_enabled FROM users WHERE username=? AND password=?', 
                (username, hashed)
            )
            if result:
                user = result[0]
                if not user[2]:
                    self.notification_manager.show_notification("Аккаунт заблокирован", "error")
                    return
                self.current_user = {"id": user[0], "username": user[1]}
                self.two_factor_enabled = bool(user[3])
                self.security_manager = SecurityManager(self.current_user['id'])
                execute_db_query(
                    'UPDATE users SET last_login=? WHERE id=?', 
                    (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), user[0])
                )
                if self.remember_var.get():
                    self.user_preferences['last_username'] = username
                self.user_preferences['remember_me'] = self.remember_var.get()
                self.save_preferences()
                if self.two_factor_enabled:
                    self.show_2fa_screen()
                else:
                    self.notification_manager.show_notification(f"Добро пожаловать, {user[1]}!", "success")
                    self.show_main_menu()
            else:
                self.notification_manager.show_notification("Неверные учетные данные", "error")
        except Exception as e:
            self.notification_manager.show_notification(f"Ошибка базы данных: {str(e)}", "error")

    def show_2fa_screen(self):
        self.clear_window()
        self.main_frame = ResponsiveFrame(self.root, self.style_manager.colors['background'])
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        card, inner_frame = self.create_adaptive_card(self.main_frame, width=400, height=300)
        card.place(relx=0.5, rely=0.5, anchor="center")
        self.two_factor_code = self.security_manager.generate_2fa_code()
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        cursor.execute('SELECT email FROM users WHERE id=?', (self.current_user['id'],))
        result = cursor.fetchone()
        user_email = result[0] if result else None
        conn.close()
        if user_email:
            EmailService.send_email(
                user_email,
                "Код двухфакторной аутентификации EcoPay",
                f"Ваш код подтверждения: {self.two_factor_code}"
            )
        title_label = tk.Label(inner_frame,
                             text="Двухфакторная аутентификация",
                             font=("Segoe UI", 18, "bold"),
                             bg=self.style_manager.colors['card_bg'],
                             fg=self.style_manager.colors['text_primary'])
        title_label.pack(pady=(0, 10))
        info_label = tk.Label(inner_frame,
                            text="Код подтверждения отправлен на вашу почту",
                            font=("Segoe UI", 11),
                            bg=self.style_manager.colors['card_bg'],
                            fg=self.style_manager.colors['text_secondary'])
        info_label.pack(pady=(0, 20))
        code_frame = tk.Frame(inner_frame, bg=self.style_manager.colors['card_bg'])
        code_frame.pack(fill="x", pady=10)
        code_label = tk.Label(code_frame,
                            text="Код подтверждения:",
                            font=("Segoe UI", 11),
                            bg=self.style_manager.colors['card_bg'],
                            fg=self.style_manager.colors['text_secondary'])
        code_label.pack(anchor="w")
        self.code_var = tk.StringVar()
        code_entry = ttk.Entry(code_frame,
                             textvariable=self.code_var,
                             font=("Segoe UI", 14),
                             justify="center")
        code_entry.pack(fill="x", pady=5)
        code_entry.focus()
        button_frame = tk.Frame(inner_frame, bg=self.style_manager.colors['card_bg'])
        button_frame.pack(fill="x", pady=20)
        verify_btn = ttk.Button(button_frame,
                              text="Подтвердить",
                              style='Accent.TButton',
                              command=self.verify_2fa_code)
        verify_btn.pack(fill="x", pady=5)
        resend_btn = ttk.Button(button_frame,
                              text="Отправить код повторно",
                              style='Modern.TButton',
                              command=self.resend_2fa_code)
        resend_btn.pack(fill="x", pady=5)
        back_btn = ttk.Button(button_frame,
                            text="← Назад",
                            style='Modern.TButton',
                            command=self.show_login_screen)
        back_btn.pack(fill="x", pady=5)
        code_entry.bind('<Return>', lambda e: self.verify_2fa_code())

    def verify_2fa_code(self):
        entered_code = self.code_var.get().strip()
        if entered_code == self.two_factor_code:
            self.notification_manager.show_notification(f"Добро пожаловать, {self.current_user['username']}!", "success")
            self.show_main_menu()
        else:
            self.notification_manager.show_notification("Неверный код подтверждения", "error")

    def resend_2fa_code(self):
        self.two_factor_code = self.security_manager.generate_2fa_code()
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        cursor.execute('SELECT email FROM users WHERE id=?', (self.current_user['id'],))
        result = cursor.fetchone()
        user_email = result[0] if result else None
        conn.close()
        if user_email:
            EmailService.send_email(
                user_email,
                "Код двухфакторной аутентификации EcoPay",
                f"Ваш новый код подтверждения: {self.two_factor_code}"
            )
            self.notification_manager.show_notification("Новый код отправлен на вашу почту", "info")
        else:
            self.notification_manager.show_notification("Email не указан в профиле", "error")

    def show_main_menu(self):
        self.clear_window()
        self.main_frame = ResponsiveFrame(self.root, self.style_manager.colors['background'])
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        header = self.create_header()
        header.pack(fill="x", pady=(0, 20))
        content_frame = tk.Frame(self.main_frame, bg=self.style_manager.colors['background'])
        content_frame.pack(fill="both", expand=True)
        self.create_dashboard(content_frame)

    def create_header(self):
        header_frame = tk.Frame(self.main_frame, 
                               bg=self.style_manager.colors['primary'],
                               height=80)
        header_frame.pack_propagate(False)
        left_frame = tk.Frame(header_frame, bg=self.style_manager.colors['primary'])
        left_frame.pack(side="left", fill="both", expand=True, padx=20)
        welcome_label = tk.Label(left_frame,
                               text=f"Добро пожаловать, {self.current_user['username']}!",
                               font=("Segoe UI", 16, "bold"),
                               bg=self.style_manager.colors['primary'],
                               fg=self.style_manager.colors['text_primary'])
        welcome_label.pack(anchor="w", pady=20)
        right_frame = tk.Frame(header_frame, bg=self.style_manager.colors['primary'])
        right_frame.pack(side="right", padx=20)
        buttons = [
            ("🔄 Тема", self.toggle_theme),
            ("ℹ️ О программе", self.show_about),
            ("⚙️ Настройки", self.show_settings),
            ("🚪 Выход", self.logout)
        ]
        if self.current_user['username'] == 'admin':
            buttons.insert(2, ("👑 Админ", self.show_admin_panel))
        for text, command in buttons:
            btn = ttk.Button(right_frame,
                           text=text,
                           style='Modern.TButton',
                           command=command)
            btn.pack(side="left", padx=5)
        return header_frame

    def create_dashboard(self, parent):
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        cursor.execute('SELECT balance FROM users WHERE id=?', (self.current_user['id'],))
        result = cursor.fetchone()
        balance = result[0] if result else 0.0
        conn.close()
        stats_frame = tk.Frame(parent, bg=self.style_manager.colors['background'])
        stats_frame.pack(fill="x", pady=(0, 20))
        stats_cards = [
            (f"{balance:.2f} руб.", "Текущий баланс", "💰", self.show_balance),
            ("История", "Последние операции", "📊", self.show_history),
            ("Перевод", "Отправить деньги", "💸", self.show_transfer_screen)
        ]
        for value, title, icon, command in stats_cards:
            card = self.create_stat_card(stats_frame, value, title, icon, command)
            card.pack(side="left", padx=10, fill="both", expand=True)
        functions_frame = tk.Frame(parent, bg=self.style_manager.colors['background'])
        functions_frame.pack(fill="both", expand=True)
        functions = [
            ("🏢 О компании", "Информация о EcoPay", self.show_company_info),
            ("🎯 Цели", "Управление сбережениями", self.show_savings_goals),
            ("📈 Аналитика", "Графики и отчеты", self.show_analytics),
            ("🛡️ Безопасность", "Настройки безопасности", self.show_security_settings)
        ]
        for i, (title, description, command) in enumerate(functions):
            row = i // 2
            col = i % 2
            card = self.create_function_card(functions_frame, title, description, command)
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        functions_frame.grid_rowconfigure(0, weight=1)
        functions_frame.grid_rowconfigure(1, weight=1)
        functions_frame.grid_columnconfigure(0, weight=1)
        functions_frame.grid_columnconfigure(1, weight=1)

    def create_function_card(self, parent, title, description, command):
        card = Card(parent, width=300, height=150, colors=self.style_manager.colors)
        title_label = tk.Label(card.inner_frame,
                             text=title,
                             font=("Segoe UI", 16, "bold"),
                             bg=self.style_manager.colors['card_bg'],
                             fg=self.style_manager.colors['text_primary'])
        title_label.pack(anchor="nw", pady=(0, 10))
        desc_label = tk.Label(card.inner_frame,
                            text=description,
                            font=("Segoe UI", 11),
                            bg=self.style_manager.colors['card_bg'],
                            fg=self.style_manager.colors['text_secondary'],
                            wraplength=250,
                            justify="left")
        desc_label.pack(anchor="nw", fill="x")
        action_btn = ttk.Button(card.inner_frame,
                              text="Открыть →",
                              style='Modern.TButton',
                              command=command)
        action_btn.pack(side="bottom", anchor="se")
        return card

    def show_forgot_password_screen(self):
        self.clear_window()
        self.main_frame = ResponsiveFrame(self.root, self.style_manager.colors['background'])
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        card, inner_frame = self.create_adaptive_card(self.main_frame, width=400, height=300)
        card.place(relx=0.5, rely=0.5, anchor="center")
        title_label = tk.Label(inner_frame,
                             text="Восстановление пароля",
                             font=("Segoe UI", 18, "bold"),
                             bg=self.style_manager.colors['card_bg'],
                             fg=self.style_manager.colors['text_primary'])
        title_label.pack(pady=(0, 20))
        info_label = tk.Label(inner_frame,
                            text="Введите email, указанный при регистрации",
                            font=("Segoe UI", 11),
                            bg=self.style_manager.colors['card_bg'],
                            fg=self.style_manager.colors['text_secondary'])
        info_label.pack(pady=(0, 10))
        email_frame = tk.Frame(inner_frame, bg=self.style_manager.colors['card_bg'])
        email_frame.pack(fill="x", pady=10)
        email_label = tk.Label(email_frame,
                             text="Email:",
                             font=("Segoe UI", 11),
                             bg=self.style_manager.colors['card_bg'],
                             fg=self.style_manager.colors['text_secondary'])
        email_label.pack(anchor="w")
        self.recovery_email_var = tk.StringVar()
        email_entry = ttk.Entry(email_frame,
                              textvariable=self.recovery_email_var,
                              font=("Segoe UI", 12))
        email_entry.pack(fill="x", pady=5)
        button_frame = tk.Frame(inner_frame, bg=self.style_manager.colors['card_bg'])
        button_frame.pack(fill="x", pady=20)
        recover_btn = ttk.Button(button_frame,
                               text="Восстановить пароль",
                               style='Accent.TButton',
                               command=self.recover_password)
        recover_btn.pack(fill="x", pady=5)
        back_btn = ttk.Button(button_frame,
                            text="← Назад к входу",
                            style='Modern.TButton',
                            command=self.show_login_screen)
        back_btn.pack(fill="x", pady=5)

    def recover_password(self):
        email = self.recovery_email_var.get().strip()
        if not email:
            self.notification_manager.show_notification("Введите email", "error")
            return
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        cursor.execute('SELECT id, username FROM users WHERE email=?', (email,))
        user = cursor.fetchone()
        if user:
            temp_password = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
            hashed_temp_password = self.hash_password(temp_password)
            cursor.execute('UPDATE users SET password=? WHERE id=?', (hashed_temp_password, user[0]))
            conn.commit()
            conn.close()
            EmailService.send_email(
                email,
                "Восстановление пароля EcoPay",
                f"Ваш временный пароль: {temp_password}\nРекомендуем сменить его после входа в систему."
            )
            self.notification_manager.show_notification("Временный пароль отправлен на вашу почту", "success")
            self.show_login_screen()
        else:
            conn.close()
            self.notification_manager.show_notification("Пользователь с таким email не найден", "error")

    def show_company_info(self):
        self.clear_window()
        self.main_frame = ResponsiveFrame(self.root, self.style_manager.colors['background'])
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        header = self.create_simple_header("О компании EcoPay", self.show_main_menu)
        header.pack(fill="x", pady=(0, 20))
        card, inner_frame = self.create_adaptive_card(self.main_frame, width=600, height=400)
        card.pack(fill="both", expand=True)
        content = """
EcoPay - это современная финансовая платформа, 
предоставляющая надежные и удобные решения 
для управления вашими финансами.
Наши преимущества:
• Безопасность на первом месте
• Простой и интуитивный интерфейс
• Круглосуточная поддержка
• Прозрачные комиссии
• Мгновенные переводы
Основано в 2024 году.
Контакты:
Email: support@ecopay.com
Телефон: +7 (800) 555-35-35
        """
        info_label = tk.Label(inner_frame,
                            text=content,
                            font=("Segoe UI", 12),
                            bg=self.style_manager.colors['card_bg'],
                            fg=self.style_manager.colors['text_primary'],
                            justify="left")
        info_label.pack(anchor="nw", fill="both", expand=True)

    def show_history(self):
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        cursor.execute('''
            SELECT amount, receiver, timestamp, description, transaction_type, status
            FROM transactions 
            WHERE sender_id=? 
            ORDER BY timestamp DESC
        ''', (self.current_user['id'],))
        transactions = cursor.fetchall()
        conn.close()
        self.clear_window()
        self.main_frame = ResponsiveFrame(self.root, self.style_manager.colors['background'])
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        header = self.create_simple_header("История операций", self.show_main_menu)
        header.pack(fill="x", pady=(0, 20))
        tree_frame = tk.Frame(self.main_frame, bg=self.style_manager.colors['background'])
        tree_frame.pack(fill="both", expand=True)
        columns = ("amount", "receiver", "date", "type", "description", "status")
        tree = ttk.Treeview(tree_frame, columns=columns, show="headings", style="Treeview")
        tree.heading("amount", text="Сумма")
        tree.heading("receiver", text="Контрагент")
        tree.heading("date", text="Дата и время")
        tree.heading("type", text="Тип операции")
        tree.heading("description", text="Описание")
        tree.heading("status", text="Статус")
        tree.column("amount", width=120)
        tree.column("receiver", width=150)
        tree.column("date", width=150)
        tree.column("type", width=120)
        tree.column("description", width=200)
        tree.column("status", width=100)
        for amount, receiver, timestamp, description, trans_type, status in transactions:
            if amount < 0:
                amount_display = f"{-amount:.2f} руб."
                display_text = f"- {amount_display}"
                amount_color = "red"
            else:
                amount_display = f"{amount:.2f} руб."
                display_text = f"+ {amount_display}"
                amount_color = "green"
            try:
                dt = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
                formatted_date = dt.strftime("%d.%m.%Y %H:%M")
            except:
                formatted_date = timestamp
            tree.insert("", "end", values=(
                display_text,
                receiver,
                formatted_date,
                self.get_transaction_type_display(trans_type),
                description or "-",
                status
            ))
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def show_transfer_screen(self):
        self.clear_window()
        self.main_frame = ResponsiveFrame(self.root, self.style_manager.colors['background'])
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        header = self.create_simple_header("Перевод средств", self.show_main_menu)
        header.pack(fill="x", pady=(0, 20))
        card, inner_frame = self.create_adaptive_card(self.main_frame, width=500, height=400)
        card.pack(fill="both", expand=True)
        form_frame = tk.Frame(inner_frame, bg=self.style_manager.colors['card_bg'])
        form_frame.pack(fill="both", expand=True, pady=20)
        fields = [
            ("Получатель", "receiver"),
            ("Сумма перевода (руб)", "amount"),
            ("Описание", "description")
        ]
        self.transfer_vars = {}
        for label_text, var_name in fields:
            field_frame = tk.Frame(form_frame, bg=self.style_manager.colors['card_bg'])
            field_frame.pack(fill="x", pady=12)
            field_label = tk.Label(field_frame, 
                                 text=label_text,
                                 font=("Segoe UI", 11),
                                 bg=self.style_manager.colors['card_bg'],
                                 fg=self.style_manager.colors['text_secondary'])
            field_label.pack(anchor="w")
            var = tk.StringVar()
            self.transfer_vars[var_name] = var
            entry = ttk.Entry(field_frame, 
                            textvariable=var,
                            font=("Segoe UI", 12))
            entry.pack(fill="x", pady=5)
        transfer_btn = ttk.Button(form_frame,
                                text="Выполнить перевод",
                                style='Accent.TButton',
                                command=self.execute_transfer)
        transfer_btn.pack(fill="x", pady=20)

    def execute_transfer(self):
        receiver = self.transfer_vars["receiver"].get().strip()
        amount_str = self.transfer_vars["amount"].get().strip()
        description = self.transfer_vars["description"].get().strip()
        if not receiver or not amount_str:
            self.notification_manager.show_notification("Заполните все обязательные поля", "error")
            return
        try:
            amount = float(amount_str)
            if amount <= 0:
                self.notification_manager.show_notification("Сумма должна быть положительной", "error")
                return
        except ValueError:
            self.notification_manager.show_notification("Неверный формат суммы", "error")
            return
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        cursor.execute('SELECT balance FROM users WHERE id=?', (self.current_user['id'],))
        result = cursor.fetchone()
        current_balance = result[0] if result else 0.0
        if current_balance < amount:
            conn.close()
            self.notification_manager.show_notification("Недостаточно средств на счете", "error")
            return
        cursor.execute('SELECT id, username FROM users WHERE username=?', (receiver,))
        receiver_user = cursor.fetchone()
        if not receiver_user:
            conn.close()
            self.notification_manager.show_notification("Получатель не найден", "error")
            return
        receiver_id, receiver_username = receiver_user
        if receiver_id == self.current_user['id']:
            conn.close()
            self.notification_manager.show_notification("Нельзя переводить себе", "error")
            return
        try:
            cursor.execute('UPDATE users SET balance=balance-? WHERE id=?', 
                     (amount, self.current_user['id']))
            cursor.execute('UPDATE users SET balance=balance+? WHERE id=?', 
                     (amount, receiver_id))
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute('''
                INSERT INTO transactions (amount, receiver, sender_id, transaction_type, description, timestamp, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (-amount, receiver_username, self.current_user['id'], 'transfer', description, timestamp, 'completed'))
            cursor.execute('''
                INSERT INTO transactions (amount, receiver, sender_id, transaction_type, description, timestamp, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (amount, self.current_user['username'], receiver_id, 'receipt', description, timestamp, 'completed'))
            conn.commit()
            conn.close()
            self.notification_manager.show_notification(
                f"Перевод на сумму {amount:.2f} руб. пользователю {receiver} выполнен успешно", 
                "success"
            )
            self.show_main_menu()
        except Exception as e:
            conn.rollback()
            conn.close()
            self.notification_manager.show_notification(f"Ошибка при переводе: {str(e)}", "error")

    def show_admin_panel(self):
        self.clear_window()
        self.main_frame = ResponsiveFrame(self.root, self.style_manager.colors['background'])
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        header = self.create_simple_header("Панель администратора", self.show_main_menu)
        header.pack(fill="x", pady=(0, 20))
        notebook = ttk.Notebook(self.main_frame)
        notebook.pack(fill="both", expand=True)
        users_frame = ttk.Frame(notebook)
        notebook.add(users_frame, text="Пользователи")
        transactions_frame = ttk.Frame(notebook)
        notebook.add(transactions_frame, text="Транзакции")
        stats_frame = ttk.Frame(notebook)
        notebook.add(stats_frame, text="Статистика")
        self.setup_admin_users_tab(users_frame)
        self.setup_admin_transactions_tab(transactions_frame)
        self.setup_admin_stats_tab(stats_frame)

    def setup_admin_users_tab(self, parent):
        columns = ("id", "username", "email", "balance", "last_login", "is_active")
        tree = ttk.Treeview(parent, columns=columns, show="headings")
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        cursor.execute('SELECT id, username, email, balance, last_login, is_active FROM users')
        users = cursor.fetchall()
        conn.close()
        for user in users:
            tree.insert("", "end", values=user)
        tree.pack(fill="both", expand=True, padx=10, pady=10)
        button_frame = tk.Frame(parent, bg=self.style_manager.colors['background'])
        button_frame.pack(fill="x", padx=10, pady=10)
        block_btn = ttk.Button(button_frame,
                             text="Блокировать/Разблокировать",
                             command=lambda: self.toggle_user_status(tree))
        block_btn.pack(side="left", padx=5)
        refresh_btn = ttk.Button(button_frame,
                               text="Обновить",
                               command=lambda: self.refresh_admin_users(tree))
        refresh_btn.pack(side="left", padx=5)

    def toggle_user_status(self, tree):
        selected = tree.selection()
        if not selected:
            self.notification_manager.show_notification("Выберите пользователя", "error")
            return
        item = selected[0]
        user_id = tree.item(item, "values")[0]
        current_status = tree.item(item, "values")[5]
        new_status = 0 if int(current_status) else 1
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        cursor.execute('UPDATE users SET is_active=? WHERE id=?', (new_status, user_id))
        conn.commit()
        conn.close()
        self.refresh_admin_users(tree)
        self.notification_manager.show_notification("Статус пользователя изменен", "success")

    def refresh_admin_users(self, tree):
        for item in tree.get_children():
            tree.delete(item)
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        cursor.execute('SELECT id, username, email, balance, last_login, is_active FROM users')
        users = cursor.fetchall()
        conn.close()
        for user in users:
            tree.insert("", "end", values=user)

    def setup_admin_transactions_tab(self, parent):
        columns = ("id", "amount", "receiver", "sender_id", "type", "timestamp", "description")
        tree = ttk.Treeview(parent, columns=columns, show="headings")
        for col in columns:
            tree.heading(col, text=col)
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, amount, receiver, sender_id, transaction_type, timestamp, description
            FROM transactions 
            ORDER BY timestamp DESC
        ''')
        transactions = cursor.fetchall()
        conn.close()
        for transaction in transactions:
            tree.insert("", "end", values=transaction)
        tree.pack(fill="both", expand=True, padx=10, pady=10)

    def setup_admin_stats_tab(self, parent):
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM users')
        total_users = cursor.fetchone()[0]
        cursor.execute('SELECT COUNT(*) FROM transactions')
        total_transactions = cursor.fetchone()[0]
        cursor.execute('SELECT SUM(balance) FROM users')
        total_balance = cursor.fetchone()[0] or 0
        cursor.execute('SELECT SUM(amount) FROM transactions WHERE amount < 0')
        total_spent = cursor.fetchone()[0] or 0
        conn.close()
        stats_text = f"""
Общая статистика системы:
Пользователи: {total_users}
Транзакции: {total_transactions}
Общий баланс: {total_balance:.2f} руб.
Общие расходы: {-total_spent:.2f} руб.
        """
        stats_label = tk.Label(parent,
                             text=stats_text,
                             font=("Segoe UI", 12),
                             justify="left")
        stats_label.pack(anchor="nw", padx=20, pady=20)

    def show_about(self):
        about_text = """
EcoPay - Финансовое приложение
Версия: 2.0
Разработчик: Команда EcoPay
Дата сборки: 2024
Функциональность:
• Управление личными финансами
• Безопасные переводы
• Система целей и сбережений
• Детальная аналитика
• Двухфакторная аутентификация
Технологии:
• Python 3.x
• Tkinter для GUI
• SQLite для хранения данных
• Matplotlib для графиков
Лицензия: MIT
        """
        messagebox.showinfo("О программе", about_text)

    def show_settings(self):
        self.clear_window()
        self.main_frame = ResponsiveFrame(self.root, self.style_manager.colors['background'])
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        header = self.create_simple_header("Настройки", self.show_main_menu)
        header.pack(fill="x", pady=(0, 20))
        card, inner_frame = self.create_adaptive_card(self.main_frame, width=600, height=500)
        card.pack(fill="both", expand=True)
        settings_sections = [
            ("Внешний вид", [
                ("Тема приложения", self.toggle_theme)
            ]),
            ("Безопасность", [
                ("Сменить пароль", self.show_change_password),
                ("Двухфакторная аутентификация", self.toggle_2fa)
            ]),
            ("Уведомления", [
                ("Email уведомления", self.toggle_email_notifications),
                ("SMS уведомления", self.toggle_sms_notifications)
            ])
        ]
        for section_title, options in settings_sections:
            section_frame = tk.Frame(inner_frame, bg=self.style_manager.colors['card_bg'])
            section_frame.pack(fill="x", pady=15)
            section_label = tk.Label(section_frame,
                                   text=section_title,
                                   font=("Segoe UI", 14, "bold"),
                                   bg=self.style_manager.colors['card_bg'],
                                   fg=self.style_manager.colors['text_primary'])
            section_label.pack(anchor="w", pady=(0, 10))
            for option_text, command in options:
                option_frame = tk.Frame(section_frame, bg=self.style_manager.colors['card_bg'])
                option_frame.pack(fill="x", pady=5)
                option_btn = ttk.Button(option_frame,
                                      text=option_text,
                                      style='Modern.TButton',
                                      command=command)
                option_btn.pack(fill="x")

    def create_simple_header(self, title, back_command):
        header_frame = tk.Frame(self.main_frame, 
                               bg=self.style_manager.colors['primary'],
                               height=60)
        header_frame.pack_propagate(False)
        back_btn = ttk.Button(header_frame,
                            text="← Назад",
                            style='Modern.TButton',
                            command=back_command)
        back_btn.pack(side="left", padx=20, pady=15)
        title_label = tk.Label(header_frame,
                             text=title,
                             font=("Segoe UI", 20, "bold"),
                             bg=self.style_manager.colors['primary'],
                             fg=self.style_manager.colors['text_primary'])
        title_label.pack(side="left", padx=20, pady=15)
        return header_frame

    def logout(self):
        self.current_user = None
        self.security_manager = None
        self.show_login_screen()
        self.notification_manager.show_notification("Вы вышли из системы", "info")

    def show_savings_goals(self):
        self.clear_window()
        self.main_frame = ResponsiveFrame(self.root, self.style_manager.colors['background'])
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        header = self.create_simple_header("Цели сбережений", self.show_main_menu)
        header.pack(fill="x", pady=(0, 20))
        content_frame = tk.Frame(self.main_frame, bg=self.style_manager.colors['background'])
        content_frame.pack(fill="both", expand=True)
        add_btn = ttk.Button(content_frame,
                           text="+ Добавить новую цель",
                           style='Accent.TButton',
                           command=self.show_add_savings_goal)
        add_btn.pack(pady=(0, 20))
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, goal_name, target_amount, current_amount, deadline, is_completed
            FROM savings_goals 
            WHERE user_id=?
            ORDER BY created_at DESC
        ''', (self.current_user['id'],))
        goals = cursor.fetchall()
        conn.close()
        if goals:
            for goal in goals:
                goal_card = self.create_savings_goal_card(content_frame, goal)
                goal_card.pack(fill="x", pady=5)
        else:
            no_goals_label = tk.Label(content_frame,
                                    text="У вас пока нет целей сбережений",
                                    font=("Segoe UI", 14),
                                    bg=self.style_manager.colors['background'],
                                    fg=self.style_manager.colors['text_secondary'])
            no_goals_label.pack(anchor="center", pady=50)

    def create_savings_goal_card(self, parent, goal):
        goal_id, name, target, current, deadline, completed = goal
        progress = (current / target) * 100 if target > 0 else 0
        card = Card(parent, height=100, colors=self.style_manager.colors)
        progress_frame = tk.Frame(card.inner_frame, bg=self.style_manager.colors['card_bg'])
        progress_frame.pack(fill="x", pady=5)
        progress_label = tk.Label(progress_frame,
                                text=f"{progress:.1f}%",
                                font=("Segoe UI", 10),
                                bg=self.style_manager.colors['card_bg'],
                                fg=self.style_manager.colors['text_secondary'])
        progress_label.pack(side="right")
        progress_bar = ttk.Progressbar(progress_frame,
                                     value=progress,
                                     maximum=100)
        progress_bar.pack(fill="x")
        info_frame = tk.Frame(card.inner_frame, bg=self.style_manager.colors['card_bg'])
        info_frame.pack(fill="x")
        name_label = tk.Label(info_frame,
                            text=name,
                            font=("Segoe UI", 14, "bold"),
                            bg=self.style_manager.colors['card_bg'],
                            fg=self.style_manager.colors['text_primary'])
        name_label.pack(anchor="w")
        amount_label = tk.Label(info_frame,
                              text=f"{current:.2f} / {target:.2f} руб.",
                              font=("Segoe UI", 12),
                              bg=self.style_manager.colors['card_bg'],
                              fg=self.style_manager.colors['text_secondary'])
        amount_label.pack(anchor="w")
        if deadline:
            deadline_label = tk.Label(info_frame,
                                    text=f"До: {deadline}",
                                    font=("Segoe UI", 10),
                                    bg=self.style_manager.colors['card_bg'],
                                    fg=self.style_manager.colors['text_secondary'])
            deadline_label.pack(anchor="w")
        if not completed:
            button_frame = tk.Frame(card.inner_frame, bg=self.style_manager.colors['card_bg'])
            button_frame.pack(fill="x", pady=(5, 0))
            add_money_btn = ttk.Button(button_frame,
                                     text="Добавить средства",
                                     style='Modern.TButton',
                                     command=lambda: self.add_to_savings_goal(goal_id))
            add_money_btn.pack(side="left", padx=(0, 5))
            complete_btn = ttk.Button(button_frame,
                                    text="Завершить",
                                    style='Accent.TButton',
                                    command=lambda: self.complete_savings_goal(goal_id))
            complete_btn.pack(side="left")
        return card

    def show_add_savings_goal(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Новая цель сбережений")
        dialog.geometry("400x300")
        dialog.configure(bg=self.style_manager.colors['background'])
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")
        form_frame = tk.Frame(dialog, bg=self.style_manager.colors['background'], padx=20, pady=20)
        form_frame.pack(fill="both", expand=True)
        fields = [
            ("Название цели", "name"),
            ("Целевая сумма (руб)", "target"),
            ("Крайний срок (необязательно)", "deadline")
        ]
        self.savings_goal_vars = {}
        for label_text, var_name in fields:
            field_frame = tk.Frame(form_frame, bg=self.style_manager.colors['background'])
            field_frame.pack(fill="x", pady=10)
            field_label = tk.Label(field_frame,
                                 text=label_text,
                                 font=("Segoe UI", 11),
                                 bg=self.style_manager.colors['background'],
                                 fg=self.style_manager.colors['text_primary'])
            field_label.pack(anchor="w")
            var = tk.StringVar()
            self.savings_goal_vars[var_name] = var
            entry = ttk.Entry(field_frame,
                            textvariable=var,
                            font=("Segoe UI", 12))
            entry.pack(fill="x", pady=5)
        button_frame = tk.Frame(form_frame, bg=self.style_manager.colors['background'])
        button_frame.pack(fill="x", pady=20)
        save_btn = ttk.Button(button_frame,
                            text="Создать цель",
                            style='Accent.TButton',
                            command=lambda: self.save_savings_goal(dialog))
        save_btn.pack(fill="x", pady=5)
        cancel_btn = ttk.Button(button_frame,
                              text="Отмена",
                              style='Modern.TButton',
                              command=dialog.destroy)
        cancel_btn.pack(fill="x", pady=5)

    def save_savings_goal(self, dialog):
        name = self.savings_goal_vars["name"].get().strip()
        target_str = self.savings_goal_vars["target"].get().strip()
        deadline = self.savings_goal_vars["deadline"].get().strip()
        if not name or not target_str:
            self.notification_manager.show_notification("Заполните обязательные поля", "error")
            return
        try:
            target = float(target_str)
            if target <= 0:
                self.notification_manager.show_notification("Целевая сумма должна быть положительной", "error")
                return
        except ValueError:
            self.notification_manager.show_notification("Неверный формат суммы", "error")
            return
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO savings_goals (user_id, goal_name, target_amount, deadline)
            VALUES (?, ?, ?, ?)
        ''', (self.current_user['id'], name, target, deadline or None))
        conn.commit()
        conn.close()
        dialog.destroy()
        self.notification_manager.show_notification("Цель сбережений создана", "success")
        self.show_savings_goals()

    def add_to_savings_goal(self, goal_id):
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить средства")
        dialog.geometry("300x200")
        dialog.configure(bg=self.style_manager.colors['background'])
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")
        form_frame = tk.Frame(dialog, bg=self.style_manager.colors['background'], padx=20, pady=20)
        form_frame.pack(fill="both", expand=True)
        amount_label = tk.Label(form_frame,
                              text="Сумма для добавления:",
                              font=("Segoe UI", 11),
                              bg=self.style_manager.colors['background'],
                              fg=self.style_manager.colors['text_primary'])
        amount_label.pack(anchor="w", pady=(0, 10))
        self.add_to_goal_var = tk.StringVar()
        amount_entry = ttk.Entry(form_frame,
                               textvariable=self.add_to_goal_var,
                               font=("Segoe UI", 12))
        amount_entry.pack(fill="x", pady=(0, 20))
        amount_entry.focus()
        button_frame = tk.Frame(form_frame, bg=self.style_manager.colors['background'])
        button_frame.pack(fill="x")
        add_btn = ttk.Button(button_frame,
                           text="Добавить",
                           style='Accent.TButton',
                           command=lambda: self.process_add_to_goal(goal_id, dialog))
        add_btn.pack(fill="x", pady=5)
        cancel_btn = ttk.Button(button_frame,
                              text="Отмена",
                              style='Modern.TButton',
                              command=dialog.destroy)
        cancel_btn.pack(fill="x", pady=5)
        amount_entry.bind('<Return>', lambda e: self.process_add_to_goal(goal_id, dialog))

    def process_add_to_goal(self, goal_id, dialog):
        amount_str = self.add_to_goal_var.get().strip()
        if not amount_str:
            self.notification_manager.show_notification("Введите сумму", "error")
            return
        try:
            amount = float(amount_str)
            if amount <= 0:
                self.notification_manager.show_notification("Сумма должна быть положительной", "error")
                return
        except ValueError:
            self.notification_manager.show_notification("Неверный формат суммы", "error")
            return
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        cursor.execute('SELECT balance FROM users WHERE id=?', (self.current_user['id'],))
        result = cursor.fetchone()
        current_balance = result[0] if result else 0.0
        if current_balance < amount:
            conn.close()
            self.notification_manager.show_notification("Недостаточно средств на счете", "error")
            return
        cursor.execute('UPDATE savings_goals SET current_amount=current_amount+? WHERE id=?', 
                     (amount, goal_id))
        cursor.execute('UPDATE users SET balance=balance-? WHERE id=?', 
                     (amount, self.current_user['id']))
        conn.commit()
        conn.close()
        dialog.destroy()
        self.notification_manager.show_notification(f"Добавлено {amount:.2f} руб. к цели", "success")
        self.show_savings_goals()

    def complete_savings_goal(self, goal_id):
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        cursor.execute('UPDATE savings_goals SET is_completed=1 WHERE id=?', (goal_id,))
        conn.commit()
        conn.close()
        self.notification_manager.show_notification("Цель сбережений завершена", "success")
        self.show_savings_goals()

    def show_analytics(self):
        self.clear_window()
        self.main_frame = ResponsiveFrame(self.root, self.style_manager.colors['background'])
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        header = self.create_simple_header("Аналитика финансов", self.show_main_menu)
        header.pack(fill="x", pady=(0, 20))
        analytics = AnalyticsEngine(self.current_user['id'])
        control_frame = tk.Frame(self.main_frame, bg=self.style_manager.colors['background'])
        control_frame.pack(fill="x", pady=(0, 20))
        analytics_types = [
            ("📊 Расходы", "spending"),
            ("💰 Поступления", "income"), 
            ("⚖️ Сравнение", "comparison")
        ]
        self.analytics_type_var = tk.StringVar(value="spending")
        for text, a_type in analytics_types:
            rb = tk.Radiobutton(control_frame, 
                          text=text,
                          variable=self.analytics_type_var,
                          value=a_type,
                          command=lambda: self.update_analytics_chart(analytics),
                          bg=self.style_manager.colors['background'],
                          fg=self.style_manager.colors['text_primary'],
                          selectcolor=self.style_manager.colors['accent'],
                          font=("Segoe UI", 11))
            rb.pack(side="left", padx=10)
        periods_frame = tk.Frame(self.main_frame, bg=self.style_manager.colors['background'])
        periods_frame.pack(fill="x", pady=(0, 20))
        periods = [("Неделя", "week"), ("Месяц", "month"), ("Год", "year")]
        for text, period in periods:
            btn = ttk.Button(periods_frame,
                       text=text,
                       style='Modern.TButton',
                       command=lambda p=period: self.update_analytics_chart(analytics, p))
            btn.pack(side="left", padx=5)
        self.chart_frame = tk.Frame(self.main_frame, bg=self.style_manager.colors['background'])
        self.chart_frame.pack(fill="both", expand=True)
        self.update_analytics_chart(analytics, "month")

    def show_security_settings(self):
        self.clear_window()
        self.main_frame = ResponsiveFrame(self.root, self.style_manager.colors['background'])
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        header = self.create_simple_header("Настройки безопасности", self.show_main_menu)
        header.pack(fill="x", pady=(0, 20))
        card, inner_frame = self.create_adaptive_card(self.main_frame, width=500, height=400)
        card.pack(fill="both", expand=True)
        status_frame = tk.Frame(inner_frame, bg=self.style_manager.colors['card_bg'])
        status_frame.pack(fill="x", pady=20)
        status_text = "Включена" if self.two_factor_enabled else "Отключена"
        status_color = self.style_manager.colors['success'] if self.two_factor_enabled else self.style_manager.colors['error']
        status_label = tk.Label(status_frame,
                              text=f"Двухфакторная аутентификация: {status_text}",
                              font=("Segoe UI", 14, "bold"),
                              bg=self.style_manager.colors['card_bg'],
                              fg=status_color)
        status_label.pack(anchor="w")
        button_frame = tk.Frame(inner_frame, bg=self.style_manager.colors['card_bg'])
        button_frame.pack(fill="x", pady=10)
        if not self.two_factor_enabled:
            enable_2fa_btn = ttk.Button(button_frame,
                                      text="Включить 2FA",
                                      style='Accent.TButton',
                                      command=self.enable_2fa)
            enable_2fa_btn.pack(fill="x", pady=5)
        else:
            disable_2fa_btn = ttk.Button(button_frame,
                                       text="Отключить 2FA",
                                       style='Modern.TButton',
                                       command=self.disable_2fa)
            disable_2fa_btn.pack(fill="x", pady=5)
        change_password_btn = ttk.Button(button_frame,
                                       text="Сменить пароль",
                                       style='Modern.TButton',
                                       command=self.show_change_password)
        change_password_btn.pack(fill="x", pady=5)
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        cursor.execute('SELECT last_login FROM users WHERE id=?', (self.current_user['id'],))
        result = cursor.fetchone()
        last_login = result[0] if result else "Неизвестно"
        conn.close()
        info_frame = tk.Frame(inner_frame, bg=self.style_manager.colors['card_bg'])
        info_frame.pack(fill="x", pady=20)
        login_label = tk.Label(info_frame,
                             text=f"Последний вход: {last_login}",
                             font=("Segoe UI", 11),
                             bg=self.style_manager.colors['card_bg'],
                             fg=self.style_manager.colors['text_secondary'])
        login_label.pack(anchor="w")

    def enable_2fa(self):
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        cursor.execute('SELECT email FROM users WHERE id=?', (self.current_user['id'],))
        result = cursor.fetchone()
        user_email = result[0] if result else None
        if not user_email:
            conn.close()
            self.notification_manager.show_notification("Для включения 2FA укажите email в настройках профиля", "error")
            return
        cursor.execute('UPDATE users SET two_factor_enabled=1 WHERE id=?', (self.current_user['id'],))
        conn.commit()
        conn.close()
        self.two_factor_enabled = True
        self.save_preferences()
        self.notification_manager.show_notification("Двухфакторная аутентификация включена", "success")
        self.show_security_settings()

    def disable_2fa(self):
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        cursor.execute('UPDATE users SET two_factor_enabled=0 WHERE id=?', (self.current_user['id'],))
        conn.commit()
        conn.close()
        self.two_factor_enabled = False
        self.save_preferences()
        self.notification_manager.show_notification("Двухфакторная аутентификация отключена", "success")
        self.show_security_settings()

    def show_change_password(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Смена пароля")
        dialog.geometry("400x300")
        dialog.configure(bg=self.style_manager.colors['background'])
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")
        form_frame = tk.Frame(dialog, bg=self.style_manager.colors['background'], padx=20, pady=20)
        form_frame.pack(fill="both", expand=True)
        fields = [
            ("Текущий пароль", "current", True),
            ("Новый пароль", "new", True),
            ("Подтвердите новый пароль", "confirm", True)
        ]
        self.password_change_vars = {}
        for label_text, var_name, is_password in fields:
            field_frame = tk.Frame(form_frame, bg=self.style_manager.colors['background'])
            field_frame.pack(fill="x", pady=10)
            field_label = tk.Label(field_frame,
                                 text=label_text,
                                 font=("Segoe UI", 11),
                                 bg=self.style_manager.colors['background'],
                                 fg=self.style_manager.colors['text_primary'])
            field_label.pack(anchor="w")
            var = tk.StringVar()
            self.password_change_vars[var_name] = var
            entry = ttk.Entry(field_frame,
                            textvariable=var,
                            show='*' if is_password else '',
                            font=("Segoe UI", 12))
            entry.pack(fill="x", pady=5)
        button_frame = tk.Frame(form_frame, bg=self.style_manager.colors['background'])
        button_frame.pack(fill="x", pady=20)
        save_btn = ttk.Button(button_frame,
                            text="Сменить пароль",
                            style='Accent.TButton',
                            command=lambda: self.process_password_change(dialog))
        save_btn.pack(fill="x", pady=5)
        cancel_btn = ttk.Button(button_frame,
                              text="Отмена",
                              style='Modern.TButton',
                              command=dialog.destroy)
        cancel_btn.pack(fill="x", pady=5)

    def process_password_change(self, dialog):
        current = self.password_change_vars["current"].get()
        new = self.password_change_vars["new"].get()
        confirm = self.password_change_vars["confirm"].get()
        if not current or not new or not confirm:
            self.notification_manager.show_notification("Заполните все поля", "error")
            return
        if new != confirm:
            self.notification_manager.show_notification("Новые пароли не совпадают", "error")
            return
        conn = sqlite3.connect('user_data.db')
        cursor = conn.cursor()
        cursor.execute('SELECT password FROM users WHERE id=?', (self.current_user['id'],))
        result = cursor.fetchone()
        current_hashed = result[0] if result else None
        if current_hashed != self.hash_password(current):
            conn.close()
            self.notification_manager.show_notification("Неверный текущий пароль", "error")
            return
        is_strong, feedback = self.validate_password_strength(new)
        if not is_strong:
            conn.close()
            self.notification_manager.show_notification(feedback, "error")
            return
        new_hashed = self.hash_password(new)
        cursor.execute('UPDATE users SET password=? WHERE id=?', (new_hashed, self.current_user['id']))
        conn.commit()
        conn.close()
        dialog.destroy()
        self.notification_manager.show_notification("Пароль успешно изменен", "success")

    def toggle_2fa(self):
        if self.two_factor_enabled:
            self.disable_2fa()
        else:
            self.enable_2fa()

    def toggle_email_notifications(self):
        self.email_notifications = not self.email_notifications
        self.save_preferences()
        status = "включены" if self.email_notifications else "отключены"
        self.notification_manager.show_notification(f"Email уведомления {status}", "success")

    def toggle_sms_notifications(self):
        self.sms_notifications = not self.sms_notifications
        self.save_preferences()
        status = "включены" if self.sms_notifications else "отключены"
        self.notification_manager.show_notification(f"SMS уведомления {status}", "success")

    def get_user_balance(self):
        try:
            result = execute_db_query(
                'SELECT balance FROM users WHERE id=?', 
                (self.current_user['id'],)
            )
            return result[0][0] if result else 0.0
        except Exception as e:
            self.notification_manager.show_notification(f"Ошибка получения баланса: {str(e)}", "error")
            return 0.0

if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()