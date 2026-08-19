import sqlite3
import json
from datetime import datetime
from pathlib import Path
from app.config import settings

DB_FILE = settings.BASE_DIR / "cita_saas.db"

def get_db_connection():
    conn = sqlite3.connect(str(DB_FILE))
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Tabela de Usuários (Autenticação RBAC)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        name TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'OPERATOR',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Tabela de Clientes para Agendamento Multi-NIE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS client_profiles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        doc_type TEXT NOT NULL, -- NIE, PASSPORT, DNI
        doc_value TEXT NOT NULL,
        phone TEXT NOT NULL,
        email TEXT NOT NULL,
        province TEXT NOT NULL DEFAULT 'BARCELONA',
        operation_code TEXT NOT NULL DEFAULT '4010', -- Toma de Huellas por padrao
        offices_json TEXT DEFAULT '[]',
        cert_path TEXT,
        cert_password TEXT,
        status TEXT NOT NULL DEFAULT 'PENDING', -- PENDING, IN_PROGRESS, SUCCESS, FAILED
        pdf_path TEXT,
        last_attempt TIMESTAMP,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Destrava qualquer status 'IN_PROGRESS' preso de reinicializacoes anteriores
    cursor.execute("UPDATE client_profiles SET status = 'PENDING' WHERE status = 'IN_PROGRESS'")

    # Garante que colunas cert_path e cert_password existam em bancos sqlite legados
    cursor.execute("PRAGMA table_info(client_profiles)")
    columns = [row[1] for row in cursor.fetchall()]
    if "cert_path" not in columns:
        cursor.execute("ALTER TABLE client_profiles ADD COLUMN cert_path TEXT")
    if "cert_password" not in columns:
        cursor.execute("ALTER TABLE client_profiles ADD COLUMN cert_password TEXT")

    # Tabela de Configurações Globais (Chaves e Certificado Padrão)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS saas_settings (
        id INTEGER PRIMARY KEY DEFAULT 1,
        public_connect_key TEXT DEFAULT 'PUB_KEY_GOV_SPAIN_2026_88A9F',
        anticaptcha_key TEXT DEFAULT '',
        default_cert_path TEXT DEFAULT '',
        default_cert_password TEXT DEFAULT '',
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Tabela de Regras do Agendador Inteligente (Cron de Horarios de Pico)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cron_rules (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        cron_expression TEXT NOT NULL, -- Ex: "55 8 * * 4" (Quinta-feira 08:55)
        province TEXT NOT NULL,
        operation_code TEXT NOT NULL,
        is_active INTEGER NOT NULL DEFAULT 1,
        last_executed TIMESTAMP,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Tabela de Logs de Tentativas em Tempo Real
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS bot_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        level TEXT NOT NULL DEFAULT 'INFO',
        message TEXT NOT NULL,
        client_id INTEGER,
        FOREIGN KEY(client_id) REFERENCES client_profiles(id)
    )
    """)

    # Configuração Padrão Inicial
    cursor.execute("INSERT OR IGNORE INTO saas_settings (id, public_connect_key, default_cert_path) VALUES (1, 'PUB_KEY_GOV_SPAIN_2026_88A9F', '')")

    # Usuario Admin Padrao
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            "INSERT INTO users (email, password_hash, name, role) VALUES (?, ?, ?, ?)",
            (
                "admin@citasaas.com",
                "$2b$12$eImiTXuWVxfM37uY4JANjO5E.5R2G/qP2J6T4P4r.Qe2K.qG4J6T4", # admin123
                "Administrador SaaS",
                "ADMIN"
            )
        )

    # As 5 Regras de Ouro do Agendamento Inteligente na Espanha
    golden_rules = [
        ("Varredura Contínua (a cada 5 min)", "*/5 * * * *", "BARCELONA", "4010", 1),
        ("Lote de Ouro Quinta-Feira (08:55 AM)", "55 8 * * 4", "BARCELONA", "4010", 1),
        ("Lote de Ouro Sexta-Feira (08:55 AM)", "55 8 * * 5", "BARCELONA", "4010", 1),
        ("Madrugada - Desistências e Expirações (00:05 AM)", "5 0 * * *", "BARCELONA", "4010", 1),
        ("Turno de Almoço Administrações (12:05 PM)", "5 12 * * *", "BARCELONA", "4010", 1),
    ]

    cursor.execute("SELECT COUNT(*) FROM cron_rules")
    count = cursor.fetchone()[0]
    if count <= 1:
        cursor.execute("DELETE FROM cron_rules")
        for rule in golden_rules:
            cursor.execute(
                "INSERT INTO cron_rules (name, cron_expression, province, operation_code, is_active) VALUES (?, ?, ?, ?, ?)",
                rule
            )

    conn.commit()
    conn.close()

# Inicializa o banco de dados
init_db()
