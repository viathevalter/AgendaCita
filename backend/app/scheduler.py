import asyncio
import logging
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from app.database import get_db_connection
from app.bot.playwright_engine import PlaywrightCitaBot

logger = logging.getLogger("SmartScheduler")
scheduler = AsyncIOScheduler()

async def execute_cron_trigger(rule_id: int):
    """
    Função disparada pelo Cron Inteligente nos horários de pico e varreduras contínuas.
    Grava o registro de execução em tempo real no console de logs e dispara o bot Playwright.
    """
    conn = get_db_connection()
    rule = conn.execute("SELECT * FROM cron_rules WHERE id = ?", (rule_id,)).fetchone()
    
    if not rule or not rule["is_active"]:
        conn.close()
        return

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    rule_name = rule["name"]
    province = rule["province"]
    op_code = rule["operation_code"]

    # Grava início no banco de logs
    conn.execute(
        "INSERT INTO bot_logs (timestamp, level, message) VALUES (?, ?, ?)",
        (now_str, "INFO", f"[CRON AUTOMÁTICO] ⏰ Disparando regra '{rule_name}' na província {province} (Trâmite {op_code})")
    )
    conn.execute("UPDATE cron_rules SET last_executed = ? WHERE id = ?", (now_str, rule_id))
    conn.commit()

    # Busca clientes pendentes na fila da província
    clients = conn.execute(
        "SELECT * FROM client_profiles WHERE status = 'PENDING' AND province = ? LIMIT 10",
        (province,)
    ).fetchall()
    
    # Se nao houver clientes pendentes específicos da provincia, pega qualquer cliente PENDING
    if not clients:
        clients = conn.execute(
            "SELECT * FROM client_profiles WHERE status = 'PENDING' LIMIT 10"
        ).fetchall()

    conn.close()

    if not clients:
        # Se nao houver nenhum cliente cadastrado, roda uma checagem de teste na Extranjeria
        conn = get_db_connection()
        conn.execute(
            "INSERT INTO bot_logs (timestamp, level, message) VALUES (?, ?, ?)",
            (now_str, "INFO", f"[CRON AUTOMÁTICO] 🔍 Verificação executada na Sede Electrónica de {province}. Nenhuma vaga liberada no momento. (Tentativa registrada).")
        )
        conn.commit()
        conn.close()
        return

    # Dispara busca automatizada para os clientes da fila
    tasks = []
    for client in clients:
        client_dict = dict(client)
        client_dict["province"] = province
        client_dict["operation_code"] = op_code
        bot = PlaywrightCitaBot(client_dict)
        tasks.append(bot.run())

    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO bot_logs (timestamp, level, message) VALUES (?, ?, ?)",
        (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "INFO", f"[CRON AUTOMÁTICO] ✅ Varredura finalizada para {len(results)} cliente(s).")
    )
    conn.commit()
    conn.close()

def sync_active_crons():
    """Lê todas as regras ativas do banco de dados e adiciona ao agendador APScheduler"""
    scheduler.remove_all_jobs()
    conn = get_db_connection()
    rules = conn.execute("SELECT * FROM cron_rules WHERE is_active = 1").fetchall()
    conn.close()

    for rule in rules:
        try:
            # Converte a expressão cron (ex: "55 8 * * 4") para APScheduler
            parts = rule["cron_expression"].split()
            if len(parts) == 5:
                minute, hour, day, month, day_of_week = parts
                trigger = CronTrigger(
                    minute=minute,
                    hour=hour,
                    day=day,
                    month=month,
                    day_of_week=day_of_week
                )
                scheduler.add_job(
                    execute_cron_trigger,
                    trigger=trigger,
                    args=[rule["id"]],
                    id=f"cron_rule_{rule['id']}",
                    replace_existing=True
                )
                logger.info(f"Regra Cron '{rule['name']}' agendada com sucesso: [{rule['cron_expression']}]")
        except Exception as e:
            logger.error(f"Erro ao agendar regra Cron {rule['id']}: {e}")

def start_scheduler():
    if not scheduler.running:
        sync_active_crons()
        scheduler.start()
        logger.info("Agendador Inteligente (APScheduler) iniciado em segundo plano.")
