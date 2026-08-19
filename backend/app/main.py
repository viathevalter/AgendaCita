import os
import json
import asyncio
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, status, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel

from app.config import settings
from app.database import get_db_connection
from app.auth import create_access_token, verify_password, get_current_user
from app.permissions import Role, Permission, has_permission
from app.scheduler import start_scheduler, sync_active_crons
from app.bot.playwright_engine import PlaywrightCitaBot

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="API do SaaS Cita Bot Espanha - Automação de Agendamentos na Extranjería"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    start_scheduler()

# Modelos Pydantic
class ClientCreate(BaseModel):
    name: str
    doc_type: str = "NIE"
    doc_value: str
    phone: str
    email: str
    province: str = "BARCELONA"
    operation_code: str = "4010"
    offices_json: Optional[str] = "[]"
    cert_path: Optional[str] = ""
    cert_password: Optional[str] = ""

class SettingsUpdate(BaseModel):
    public_connect_key: Optional[str] = ""
    anticaptcha_key: Optional[str] = ""
    default_cert_path: Optional[str] = ""
    default_cert_password: Optional[str] = ""

class CronRuleCreate(BaseModel):
    name: str
    cron_expression: str = "55 8 * * 4"
    province: str = "BARCELONA"
    operation_code: str = "4010"
    is_active: bool = True

class BatchTriggerRequest(BaseModel):
    client_ids: List[int]

# Autenticação
@app.post("/api/auth/token")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE email = ?", (form_data.username,)).fetchone()
    conn.close()

    if not user or not verify_password(form_data.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-mail ou senha incorretos",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": user["email"], "role": user["role"]})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "email": user["email"],
            "name": user["name"],
            "role": user["role"]
        }
    }

@app.get("/api/auth/me")
def get_me(current_user: dict = Depends(get_current_user)):
    return current_user

# ==============================================================================
# CRUD COMPLETO DE CLIENTES (FILA MULTI-NIE & EXECUÇÃO EM MASSA)
# ==============================================================================

@app.get("/api/clients")
def list_clients():
    conn = get_db_connection()
    clients = conn.execute("SELECT * FROM client_profiles ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(c) for c in clients]

@app.post("/api/clients/reset-status")
def reset_all_statuses():
    conn = get_db_connection()
    conn.execute("UPDATE client_profiles SET status = 'PENDING' WHERE status = 'IN_PROGRESS'")
    conn.commit()
    conn.close()
    return {"message": "Status de todos os clientes destravados para PENDING com sucesso!"}

@app.post("/api/clients")
def create_client(data: ClientCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO client_profiles (name, doc_type, doc_value, phone, email, province, operation_code, offices_json, cert_path, cert_password)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (data.name, data.doc_type, data.doc_value, data.phone, data.email, data.province, data.operation_code, data.offices_json, data.cert_path, data.cert_password))
    conn.commit()
    client_id = cursor.lastrowid
    conn.close()

    return {"message": f"Cliente {data.name} cadastrado com sucesso!", "id": client_id}

@app.put("/api/clients/{client_id}")
def update_client(client_id: int, data: ClientCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE client_profiles 
        SET name = ?, doc_type = ?, doc_value = ?, phone = ?, email = ?, province = ?, operation_code = ?, cert_path = ?, cert_password = ?
        WHERE id = ?
    """, (data.name, data.doc_type, data.doc_value, data.phone, data.email, data.province, data.operation_code, data.cert_path, data.cert_password, client_id))
    conn.commit()
    conn.close()
    return {"message": f"Cliente {data.name} atualizado com sucesso!"}

@app.delete("/api/clients/{client_id}")
def delete_client(client_id: int):
    conn = get_db_connection()
    conn.execute("DELETE FROM client_profiles WHERE id = ?", (client_id,))
    conn.commit()
    conn.close()
    return {"message": "Cliente removido da fila com sucesso!"}

def _execute_playwright_background(client_dict: dict, client_id: int):
    bot = PlaywrightCitaBot(client_dict)
    res = asyncio.run(bot.run())
    
    conn = get_db_connection()
    new_status = "SUCCESS" if res.get("success") else "FAILED"
    pdf_path = res.get("pdf_path")
    conn.execute(
        "UPDATE client_profiles SET status = ?, pdf_path = ?, last_attempt = CURRENT_TIMESTAMP WHERE id = ?",
        (new_status, pdf_path, client_id)
    )
    conn.commit()
    conn.close()

@app.post("/api/clients/{client_id}/trigger")
def trigger_client_bot(client_id: int, background_tasks: BackgroundTasks):
    conn = get_db_connection()
    client = conn.execute("SELECT * FROM client_profiles WHERE id = ?", (client_id,)).fetchone()
    global_sett = conn.execute("SELECT * FROM saas_settings WHERE id = 1").fetchone()
    conn.close()

    if not client:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")

    client_dict = dict(client)
    
    if not client_dict.get("cert_path") and global_sett and global_sett["default_cert_path"]:
        client_dict["cert_path"] = global_sett["default_cert_path"]
        client_dict["cert_password"] = global_sett["default_cert_password"]

    conn = get_db_connection()
    conn.execute("UPDATE client_profiles SET status = 'IN_PROGRESS' WHERE id = ?", (client_id,))
    conn.commit()
    conn.close()

    background_tasks.add_task(_execute_playwright_background, client_dict, client_id)
    return {"message": f"Busca iniciada em segundo plano para {client_dict['name']}"}

def _execute_batch_playwright(client_ids: List[int]):
    """Executa a busca sequencial em lote para N clientes selecionados"""
    conn = get_db_connection()
    global_sett = conn.execute("SELECT * FROM saas_settings WHERE id = 1").fetchone()
    
    for cid in client_ids:
        client = conn.execute("SELECT * FROM client_profiles WHERE id = ?", (cid,)).fetchone()
        if not client:
            continue
        
        client_dict = dict(client)
        if not client_dict.get("cert_path") and global_sett and global_sett["default_cert_path"]:
            client_dict["cert_path"] = global_sett["default_cert_path"]
            client_dict["cert_password"] = global_sett["default_cert_password"]

        conn.execute("UPDATE client_profiles SET status = 'IN_PROGRESS' WHERE id = ?", (cid,))
        conn.commit()

        bot = PlaywrightCitaBot(client_dict)
        res = asyncio.run(bot.run())
        
        new_status = "SUCCESS" if res.get("success") else "FAILED"
        pdf_path = res.get("pdf_path")
        conn.execute(
            "UPDATE client_profiles SET status = ?, pdf_path = ?, last_attempt = CURRENT_TIMESTAMP WHERE id = ?",
            (new_status, pdf_path, cid)
        )
        conn.commit()
    
    conn.close()

@app.post("/api/clients/trigger-batch")
def trigger_batch_clients(data: BatchTriggerRequest, background_tasks: BackgroundTasks):
    """Dispara consultas automáticas em massa para todos os clientes selecionados"""
    if not data.client_ids:
        raise HTTPException(status_code=400, detail="Nenhum cliente selecionado")

    background_tasks.add_task(_execute_batch_playwright, data.client_ids)
    return {"message": f"Busca em massa iniciada para {len(data.client_ids)} clientes!"}

# ==============================================================================
# CONFIGURAÇÕES GLOBAIS & CERTIFICADOS
# ==============================================================================

@app.get("/api/settings")
def get_saas_settings():
    conn = get_db_connection()
    row = conn.execute("SELECT * FROM saas_settings WHERE id = 1").fetchone()
    conn.close()
    if not row:
        return {"public_connect_key": "", "anticaptcha_key": "", "default_cert_path": "", "default_cert_password": ""}
    return dict(row)

@app.post("/api/settings")
def update_saas_settings(data: SettingsUpdate):
    conn = get_db_connection()
    conn.execute("""
        UPDATE saas_settings 
        SET public_connect_key = ?, anticaptcha_key = ?, default_cert_path = ?, default_cert_password = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = 1
    """, (data.public_connect_key, data.anticaptcha_key, data.default_cert_path, data.default_cert_password))
    conn.commit()
    conn.close()
    return {"message": "Configurações e Certificado Padrão salvos com sucesso!"}

# ==============================================================================
# CRUD COMPLETO DE REGRAS DO AGENDADOR CRON (INCLUSÃO, EDIÇÃO, EXCLUSÃO)
# ==============================================================================

@app.get("/api/cron")
def list_cron_rules():
    conn = get_db_connection()
    rules = conn.execute("SELECT * FROM cron_rules ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rules]

@app.post("/api/cron")
def create_cron_rule(data: CronRuleCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO cron_rules (name, cron_expression, province, operation_code, is_active)
        VALUES (?, ?, ?, ?, ?)
    """, (data.name, data.cron_expression, data.province, data.operation_code, 1 if data.is_active else 0))
    conn.commit()
    conn.close()
    
    sync_active_crons()
    return {"message": "Regra do Cron Inteligente criada com sucesso"}

@app.put("/api/cron/{rule_id}")
def update_cron_rule(rule_id: int, data: CronRuleCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE cron_rules
        SET name = ?, cron_expression = ?, province = ?, operation_code = ?, is_active = ?
        WHERE id = ?
    """, (data.name, data.cron_expression, data.province, data.operation_code, 1 if data.is_active else 0, rule_id))
    conn.commit()
    conn.close()
    
    sync_active_crons()
    return {"message": f"Regra {data.name} atualizada com sucesso!"}

@app.delete("/api/cron/{rule_id}")
def delete_cron_rule(rule_id: int):
    conn = get_db_connection()
    conn.execute("DELETE FROM cron_rules WHERE id = ?", (rule_id,))
    conn.commit()
    conn.close()
    sync_active_crons()
    return {"message": "Regra de Cron removida com sucesso"}

@app.post("/api/cron/{rule_id}/trigger")
def trigger_cron_rule_now(rule_id: int, background_tasks: BackgroundTasks):
    conn = get_db_connection()
    rule = conn.execute("SELECT * FROM cron_rules WHERE id = ?", (rule_id,)).fetchone()
    conn.close()
    
    if not rule:
        raise HTTPException(status_code=404, detail="Regra não encontrada")
        
    from app.scheduler import execute_cron_trigger
    background_tasks.add_task(execute_cron_trigger, rule_id)
    return {"message": f"Disparo manual iniciado para a regra '{rule['name']}'"}

# ==============================================================================
# LOGS E LIMPEZA DE LOGS
# ==============================================================================

@app.get("/api/logs")
def get_bot_logs():
    conn = get_db_connection()
    logs = conn.execute("SELECT * FROM bot_logs ORDER BY id DESC LIMIT 100").fetchall()
    conn.close()
    return [dict(l) for l in logs]

@app.get("/api/logs/export-txt")
def export_bot_logs_txt():
    conn = get_db_connection()
    logs = conn.execute("SELECT * FROM bot_logs ORDER BY id ASC").fetchall()
    conn.close()
    
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    text_content = f"=== RELATÓRIO COMPLETO DE LOGS - CITABOT SAAS ESPANHA ===\n"
    text_content += f"Data do Relatório: {now_str}\n"
    text_content += f"Total de Registros: {len(logs)}\n"
    text_content += "--------------------------------------------------------------------------------\n\n"
    
    for l in logs:
        text_content += f"[{l['timestamp']}] [{l['level']}] {l['message']}\n"

    filename = f"citabot_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    return Response(
        content=text_content,
        media_type="text/plain",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@app.get("/api/logs/export-json")
def export_bot_logs_json():
    conn = get_db_connection()
    logs = conn.execute("SELECT * FROM bot_logs ORDER BY id ASC").fetchall()
    conn.close()
    json_data = json.dumps([dict(l) for l in logs], indent=2, ensure_ascii=False)
    
    filename = f"citabot_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    return Response(
        content=json_data,
        media_type="application/json",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@app.delete("/api/logs")
def clear_bot_logs():
    conn = get_db_connection()
    conn.execute("DELETE FROM bot_logs")
    conn.commit()
    conn.close()
    return {"message": "Logs limpos com sucesso!"}

@app.get("/api/artifacts/{filename}")
def get_artifact_file(filename: str):
    file_path = settings.ARTIFACTS_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Arquivo nao encontrado")
    return FileResponse(path=str(file_path))

@app.get("/api/health")
def healthcheck():
    return {
        "status": "online",
        "project": settings.PROJECT_NAME,
        "version": settings.VERSION
    }
