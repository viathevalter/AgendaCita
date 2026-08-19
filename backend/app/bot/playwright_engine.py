import os
import time
import json
import logging
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, Callable

from app.config import settings
from app.database import get_db_connection

logger = logging.getLogger("PlaywrightEngine")
logger.setLevel(logging.INFO)

class PlaywrightCitaBot:
    """
    Motor de Automação da Extranjería da Espanha usando Playwright.
    Detecta bloqueios de rede/FortiGate WAF e garante que NENHUM PDF falso seja gerado.
    """

    PROVINCE_CODES = {
        "BARCELONA": "8",
        "MADRID": "28",
        "ALICANTE": "3",
        "VALENCIA": "46",
        "S_CRUZ_TENERIFE": "38"
    }

    def __init__(self, client_data: dict, log_callback: Optional[Callable[[str, str], None]] = None):
        self.client_id = client_data.get("id")
        self.name = client_data.get("name")
        self.doc_type = client_data.get("doc_type", "NIE")
        self.doc_value = client_data.get("doc_value")
        self.phone = client_data.get("phone")
        self.email = client_data.get("email")
        self.province = client_data.get("province", "BARCELONA").upper()
        self.operation_code = client_data.get("operation_code", "4010")
        self.cert_path = client_data.get("cert_path")
        self.cert_password = client_data.get("cert_password")
        self.log_callback = log_callback

    def log(self, message: str, level: str = "INFO"):
        local_time_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        formatted_log = f"[{local_time_str}] [{level}] [{self.doc_value}] {message}"
        logger.info(formatted_log)
        
        try:
            conn = get_db_connection()
            conn.execute(
                "INSERT INTO bot_logs (timestamp, level, message, client_id) VALUES (?, ?, ?, ?)",
                (local_time_str, level, message, self.client_id)
            )
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Erro ao salvar log no DB: {e}")

        if self.log_callback:
            self.log_callback(level, message)

    async def run(self, max_retries: int = 2) -> Dict[str, Any]:
        """
        Executa a consulta com detecção estrita de Bloqueio de Rede/FortiGate e validação real de vagas.
        """
        province_code = self.PROVINCE_CODES.get(self.province, "8")
        
        self.log(f"🚀 INÍCIO DE BUSCA: {self.name} ({self.doc_value}) na província de {self.province}")

        try:
            from playwright.async_api import async_playwright
        except ImportError:
            self.log("❌ ERRO CRÍTICO: Playwright não instalado.", "ERROR")
            return {"success": False, "reason": "Playwright nao instalado"}

        for attempt in range(1, max_retries + 1):
            if attempt > 1:
                self.log(f"🔄 RETENTATIVA {attempt}/{max_retries}: Tentando nova conexão ao servidor da Espanha...", "INFO")

            async with async_playwright() as p:
                is_headless = getattr(settings, "BOT_HEADLESS", False)
                self.log(f"📍 PASSO 1/5 [Ciclo {attempt}]: Criando navegador de busca automatizada (Headless={is_headless})...")
                
                try:
                    browser = await p.chromium.launch(
                        headless=is_headless,
                        channel="chrome",
                        args=[
                            "--ignore-certificate-errors",
                            "--disable-blink-features=AutomationControlled",
                            "--no-sandbox",
                            "--disable-setuid-sandbox",
                            "--disable-dev-shm-usage",
                        ]
                    )
                except Exception:
                    browser = await p.chromium.launch(
                        headless=is_headless,
                        args=[
                            "--ignore-certificate-errors",
                            "--disable-blink-features=AutomationControlled",
                            "--no-sandbox",
                            "--disable-setuid-sandbox",
                            "--disable-dev-shm-usage",
                        ]
                    )

                client_certificates = []
                if self.cert_path and os.path.exists(self.cert_path):
                    self.log(f"🔑 CERTIFICADO DIGITAL: Injetando credencial (.pfx) da Lúcia...")
                    client_certificates.append({
                        "origin": "https://icp.administracionelectronica.gob.es",
                        "pfxPath": self.cert_path,
                        "passphrase": self.cert_password or ""
                    })

                context = await browser.new_context(
                    viewport={"width": 1280, "height": 800},
                    locale="es-ES",
                    timezone_id="Europe/Madrid",
                    client_certificates=client_certificates if client_certificates else None,
                    ignore_https_errors=True
                )

                await context.add_init_script("""
                    Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
                """)

                page = await context.new_page()

                try:
                    if self.province == "BARCELONA":
                        target_url = "https://icp.administracionelectronica.gob.es/icpplustieb/citar?p=8&locale=es"
                    elif self.province == "MADRID":
                        target_url = "https://icp.administracionelectronica.gob.es/icpplustiem/citar?p=28&locale=es"
                    else:
                        target_url = f"https://icp.administracionelectronica.gob.es/icpplus/citar?p={province_code}&locale=es"

                    self.log(f"📍 PASSO 2/5 [Ciclo {attempt}]: Conectando ao portal de Citas Previas da província de {self.province}...")
                    res1 = await page.goto(target_url, timeout=25000)
                    
                    # Aguarda o desafio JavaScript da proteção F5 BIG-IP / TSPD concluir o redirecionamento
                    await asyncio.sleep(3)

                    try:
                        await page.wait_for_selector("select", timeout=15000)
                    except Exception:
                        pass

                    # PASSO 3: Seleciona Trámite
                    self.log(f"📍 PASSO 3/5 [Ciclo {attempt}]: Selecionando procedimento (Toma de Huellas / Código {self.operation_code})...")
                    selects = await page.locator("select").all()
                    if not selects:
                        body_step3 = await page.inner_text("body")
                        if (res1 and res1.status in [403, 500, 502, 503, 504]) or any(t in body_step3 for t in ["FortiGate", "Intrusion Prevention", "Access Blocked", "403 Forbidden", "Access Denied"]):
                            self.log("⚠️ BLOQUEIO DE REDE DETECTADO (FortiGate / Firewall): A rede interceptou a conexão ao portal da Espanha.", "ERROR")
                            await browser.close()
                            return {"success": False, "reason": "Bloqueio por Firewall de Rede (FortiGate)"}

                        self.log("⚠️ Seleção de procedimento (Trámite) não encontrada no portal da Espanha.", "WARNING")
                        await browser.close()
                        if attempt < max_retries:
                            continue
                        return {"success": False, "reason": "Seleção de procedimento não encontrada"}

                    select_tramite = selects[1] if len(selects) > 1 else selects[0]
                    options = await select_tramite.locator("option").all()
                    selected = False
                    for opt in options:
                        val = await opt.get_attribute("value")
                        text = await opt.inner_text()
                        if val == str(self.operation_code) or str(self.operation_code) in text or "TOMA DE HUELLAS" in text.upper():
                            await select_tramite.select_option(value=val)
                            self.log(f"📋 Trámite selecionado: {text.strip()} (Código: {val})")
                            selected = True
                            break
                    if not selected and len(options) > 1:
                        await select_tramite.select_option(index=1)

                    btn_aceptar2 = page.locator("input#btnAceptar, input[type='submit']")
                    if await btn_aceptar2.count() > 0:
                        await btn_aceptar2.click()

                    # PASSO 4: Tela de Requisitos (div#btnEntrar / Presentación sin Cl@ve)
                    btn_entrar = page.locator("#btnEntrar, div#btnEntrar, input#btnEntrar, input[value*='Entrar']")
                    try:
                        await btn_entrar.first.wait_for(timeout=12000)
                    except Exception:
                        pass

                    if await btn_entrar.count() > 0:
                        self.log("📍 PASSO 4/5: Tela de Requisitos detectada. Acessando formulário sem Cl@ve...")
                        try:
                            await page.evaluate("document.forms[0].submit()")
                        except Exception:
                            await btn_entrar.first.click()
                        await asyncio.sleep(3)

                    # Verifica se o formulário de NIE/Passaporte realmente carregou antes do PASSO 5
                    input_doc_check = page.locator("input#txtIdCitado, input[name='txtIdCitado']")
                    if await input_doc_check.count() == 0:
                        # Tenta submeter formulário via JS caso o clique no div não tenha acionado
                        try:
                            await page.evaluate("document.forms[0].submit()")
                            await asyncio.sleep(2)
                        except Exception:
                            pass

                    input_doc_check = page.locator("input#txtIdCitado, input[name='txtIdCitado']")
                    if await input_doc_check.count() == 0:
                        body_step4 = await page.inner_text("body")
                        if any(t in body_step4 for t in ["FortiGate", "Intrusion Prevention", "Access Blocked", "403 Forbidden"]):
                            self.log("⚠️ BLOQUEIO DE REDE DETECTADO (FortiGate / Intrusion Prevention).", "ERROR")
                            await browser.close()
                            return {"success": False, "reason": "Bloqueio por Firewall de Rede (FortiGate)"}

                        self.log("⚠️ Formulário de dados do cliente (NIE/Passaporte) não carregou.", "WARNING")
                        await browser.close()
                        if attempt < max_retries:
                            continue
                        return {"success": False, "reason": "Formulário de dados do cliente não encontrado"}

                    self.log(f"📍 PASSO 5/5 [Ciclo {attempt}]: Preenchendo NIE {self.doc_value} e consultando disponibilidade de vagas no lote...")
                    
                    # Seleciona Tipo de Documento (NIE / Pasaporte / DNI)
                    if "PAS" in self.doc_type.upper():
                        rdb_pas = page.locator("input#rdbTipoDocPas, input[value*='Pasaporte']")
                        if await rdb_pas.count() > 0:
                            await rdb_pas.first.click()
                    elif "DNI" in self.doc_type.upper():
                        rdb_dni = page.locator("input#rdbTipoDocDni, input[value*='Dni']")
                        if await rdb_dni.count() > 0:
                            await rdb_dni.first.click()
                    else:
                        rdb_nie = page.locator("input#rdbTipoDocNie, input[value*='Nie']")
                        if await rdb_nie.count() > 0:
                            await rdb_nie.first.click()

                    # Preenche NIE / Passaporte
                    input_doc = page.locator("input#txtIdCitado, input[name='txtIdCitado']")
                    if await input_doc.count() > 0:
                        await input_doc.fill(self.doc_value)

                    # Preenche Nome Completo
                    input_name = page.locator("input#txtDesCitado, input[name='txtDesCitado']")
                    if await input_name.count() > 0:
                        await input_name.fill(self.name)

                    # Preenche País de Nacionalidade (se solicitado pelo formulário)
                    select_pais = page.locator("select#txtPaisNac, select[name='txtPaisNac']")
                    if await select_pais.count() > 0:
                        try:
                            options = await select_pais.locator("option").all()
                            selected = False
                            for opt in options:
                                t = (await opt.inner_text()).upper()
                                if getattr(self, "country", "BRASIL").upper() in t:
                                    val = await opt.get_attribute("value")
                                    await select_pais.select_option(value=val)
                                    selected = True
                                    break
                            if not selected and len(options) > 1:
                                await select_pais.select_option(index=1)
                        except Exception as e:
                            self.log(f"⚠️ Aviso ao selecionar país de nacionalidade: {e}", "WARNING")

                    btn_consultar = page.locator("input#btnEnviar, input#btnAceptar, button:has-text('Enviar'), button:has-text('Solicitar Cita')")
                    if await btn_consultar.count() > 0:
                        await btn_consultar.click()
                        await asyncio.sleep(4)
                        try:
                            await page.wait_for_load_state("networkidle", timeout=10000)
                        except Exception:
                            await page.wait_for_load_state("domcontentloaded", timeout=5000)

                    body_text_after = await page.inner_text("body")
                    body_lower = body_text_after.lower().strip()

                    # 1. VALIDAÇÃO DE PÁGINA EM BRANCO OU INCOMPLETA
                    if len(body_lower) < 30:
                        self.log(f"⚠️ Resposta do servidor veio em branco ou incompleta ({len(body_lower)} caracteres).", "WARNING")
                        await browser.close()
                        if attempt < max_retries:
                            continue
                        return {"success": False, "reason": "Página em branco / Erro de resposta do servidor"}

                    # 2. BLOQUEIO DE FIREWALL / REDE
                    if any(pattern in body_lower for pattern in ["fortigate", "intrusion prevention", "access blocked", "403 forbidden", "access denied"]):
                        self.log("⚠️ BLOQUEIO DE REDE DETECTADO (FortiGate / Intrusion Prevention): A rede interceptou a consulta.", "ERROR")
                        await browser.close()
                        return {"success": False, "reason": "Bloqueio por Firewall de Rede"}

                    # 3. LISTA ABRANGENTE DE FRASES QUE INDICAM INDISPONIBILIDADE DE VAGA NA ESPANHA
                    no_citas_patterns = [
                        "no hay citas",
                        "no hay cita",
                        "sin citas",
                        "no se dispone",
                        "no dispone",
                        "no hay disponib",
                        "no existe disponib",
                        "en este momento no",
                        "actualmente no",
                        "no hay suficientes",
                        "no disponemos",
                        "no hay plazas",
                        "en este momento no podemos atenderle",
                        "se ha producido un error",
                        "ha superado el número de intentos"
                    ]

                    has_no_citas = any(pattern in body_lower for pattern in no_citas_patterns)

                    # 4. TRATAMENTO DE TELA INTERMEDIÁRIA "Solicitar Cita"
                    btn_solicitar_cita = page.locator("input[value*='Solicitar Cita'], button:has-text('Solicitar Cita')")
                    if await btn_solicitar_cita.count() > 0 and not has_no_citas:
                        self.log("📍 TELA INTERMEDIÁRIA DETECTADA: Clicando em 'Solicitar Cita'...")
                        await btn_solicitar_cita.first.click()
                        await asyncio.sleep(4)
                        try:
                            await page.wait_for_load_state("networkidle", timeout=10000)
                        except Exception:
                            await page.wait_for_load_state("domcontentloaded", timeout=5000)

                        body_text_after = await page.inner_text("body")
                        body_lower = body_text_after.lower().strip()
                        has_no_citas = any(pattern in body_lower for pattern in no_citas_patterns)

                    # 5. RETORNO DE INDISPONIBILIDADE REAL
                    if has_no_citas:
                        self.log("ℹ️ CONSULTA CONCLUÍDA: Vaga NÃO disponível no momento na delegacia. Agendamento não realizado e NENHUM PDF foi gerado.", "INFO")
                        await browser.close()
                        return {"success": False, "reason": "Vaga não disponível"}

                    # 6. VERIFICAÇÃO POSITIVA DE VAGA LIBERADA
                    positive_indicators = [
                        "dispone de 5 minutos",
                        "seleccione una de las siguientes citas",
                        "citas disponibles",
                        "se han encontrado las siguientes citas",
                        "seleccione la oficina",
                        "seleccione la fecha",
                        "horarios disponibles"
                    ]
                    radio_citas = page.locator("input[type='radio'][name*='cita'], input[type='radio'][id*='lCita'], input[type='radio']")
                    select_sede = page.locator("select#idSede, select[name*='Sede'], select[name='sSede']")

                    has_positive_signal = any(ind in body_lower for ind in positive_indicators) or (await radio_citas.count() > 0) or (await select_sede.count() > 0)

                    if not has_positive_signal:
                        self.log("⚠️ TELA RETORNADA NÃO FOI RECONHECIDA COMO VAGA LIBERADA (sem opções de horário ou texto de confirmação).", "WARNING")
                        await browser.close()
                        return {"success": False, "reason": "Resultado indeterminado na consulta"}

                    # SE NENHUMA DAS FRASES DE 'SEM VAGA' APARECEU E HÁ SINAL POSITIVO: VAGA REAL FOI LIBERADA!
                    self.log("🎉 ATENÇÃO: VAGA REAL ENCONTRADA E LIBERADA NA EXTRANJERÍA! Iniciando fluxo de agendamento automático...", "SUCCESS")
                    
                    # Salva screenshot de auditoria da tela de vaga liberada
                    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
                    debug_img_path = settings.ARTIFACTS_DIR / f"vaga_liberada_{self.client_id}_{timestamp_str}.png"
                    await page.screenshot(path=str(debug_img_path))
                    self.log(f"📸 Screenshot da tela com vaga liberada gravado em: {debug_img_path.name}")

                    # PASSO 5.1: SELEÇÃO DE OFICINA/SEDE (Se aplicável)
                    select_sede = page.locator("select#idSede, select[name*='Sede'], select[name='sSede']")
                    if await select_sede.count() > 0:
                        self.log("📍 SELEÇÃO DE OFICINA: Escolhendo delegacia disponível...")
                        try:
                            options = await select_sede.locator("option").all()
                            for opt in options:
                                val = await opt.get_attribute("value")
                                text = await opt.inner_text()
                                if val and val.strip() not in ["", "-1"]:
                                    await select_sede.select_option(value=val)
                                    self.log(f"🏢 Oficina selecionada: {text.strip()}")
                                    break
                        except Exception as e:
                            self.log(f"⚠️ Aviso na seleção de oficina: {e}", "WARNING")
                        
                        btn_sig = page.locator("input#btnSiguiente, button#btnSiguiente, input[type='submit']")
                        if await btn_sig.count() > 0:
                            await btn_sig.first.click()
                            await page.wait_for_load_state("domcontentloaded", timeout=10000)

                    # PASSO 5.2: SELEÇÃO DE HORÁRIO / DATA DA CITA
                    radio_citas = page.locator("input[type='radio'][name*='cita'], input[type='radio'][id*='lCita'], input[type='radio']")
                    if await radio_citas.count() > 0:
                        self.log("📅 HORÁRIO ENCONTRADO! Selecionando a primeira vaga disponível...", "SUCCESS")
                        await radio_citas.first.check()
                        btn_sig = page.locator("input#btnSiguiente, button#btnSiguiente, input[type='submit']")
                        if await btn_sig.count() > 0:
                            await btn_sig.first.click()
                            await page.wait_for_load_state("domcontentloaded", timeout=10000)

                    # PASSO 5.3: PREENCHIMENTO DOS DADOS DE CONTATO (Telefone e E-mail)
                    input_tel = page.locator("input#txtTelefonoCitado, input[name='txtTelefonoCitado']")
                    if await input_tel.count() > 0:
                        self.log(f"📱 PREENCHENDO CONTATO: Telefone {self.phone} | E-mail {self.email}...")
                        await input_tel.fill(self.phone)

                        input_email1 = page.locator("input#emailUNO, input[name='emailUNO']")
                        if await input_email1.count() > 0:
                            await input_email1.fill(self.email)

                        input_email2 = page.locator("input#emailDOS, input[name='emailDOS']")
                        if await input_email2.count() > 0:
                            await input_email2.fill(self.email)

                        btn_sig = page.locator("input#btnSiguiente, input#btnEnviar, button:has-text('Siguiente')")
                        if await btn_sig.count() > 0:
                            await btn_sig.first.click()
                            await page.wait_for_load_state("domcontentloaded", timeout=10000)

                    # PASSO 5.4: CONFIRMAÇÃO E ACEITE DE TERMOS (chkTotal e enviarCorreo)
                    chk_total = page.locator("input#chkTotal")
                    if await chk_total.count() > 0:
                        await chk_total.check()

                    chk_email = page.locator("input#enviarCorreo")
                    if await chk_email.count() > 0:
                        await chk_email.check()

                    btn_confirmar = page.locator("input#btnConfirmar, button#btnConfirmar, input[value*='Confirmar']")
                    if await btn_confirmar.count() > 0:
                        self.log("⚡ CONFIRMANDO AGENDAMENTO OFICIAL...")
                        await btn_confirmar.click()
                        await page.wait_for_load_state("domcontentloaded", timeout=15000)

                    # PASSO 5.5: CONFIRMAÇÃO FINAL E EMISSÃO DO COMPROVANTE (PDF)
                    body_final = await page.inner_text("body")
                    if "Justificante" in body_final or "CITA CONFIRMADA" in body_final or "Confirmación" in body_final or "Cita Previa" in body_final or "justificanteFinal" in body_final:
                        timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
                        self.log("🎉 VAGA AGENDADA COM SUCESSO ABSOLUTO! Cita confirmada na Extranjería!", "SUCCESS")
                        pdf_path = settings.ARTIFACTS_DIR / f"comprobante_{self.client_id}_{timestamp_str}.pdf"
                        await page.pdf(path=str(pdf_path))
                        self.log(f"📄 Comprovante oficial legítimo salvo em: {pdf_path.name}", "SUCCESS")

                        if self.client_id:
                            try:
                                conn = get_db_connection()
                                conn.execute("UPDATE client_profiles SET status = 'COMPLETED', pdf_path = ? WHERE id = ?", (str(pdf_path), self.client_id))
                                conn.commit()
                                conn.close()
                            except Exception as db_err:
                                logger.error(f"Erro ao atualizar status do cliente: {db_err}")

                        await browser.close()
                        return {"success": True, "pdf_path": str(pdf_path)}
                    else:
                        self.log("⚠️ AVISO: Fluxo finalizado mas o comprovante final não pôde ser confirmado. Verifique o e-mail cadastrado.", "WARNING")
                        await browser.close()
                        return {"success": False, "reason": "Fluxo concluído com dúvida na confirmação final"}

                except Exception as e:
                    err_msg = str(e)
                    self.log(f"⚠️ AVISO NO CICLO {attempt}: {err_msg}", "ERROR")
                    await browser.close()
                    if attempt == max_retries:
                        self.log(f"🔴 FINALIZADO: Consulta concluída sem agendamento.", "ERROR")
                        return {"success": False, "reason": err_msg}
                    await asyncio.sleep(2)

def run_playwright_bot_sync(client_data: dict) -> dict:
    bot = PlaywrightCitaBot(client_data)
    return asyncio.run(bot.run())
