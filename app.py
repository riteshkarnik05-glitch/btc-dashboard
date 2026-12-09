import streamlit as st
import streamlit.components.v1 as components
import requests
import time
import threading
import json
import re
import io
import wave
import struct
import math
import base64
import hmac
import hashlib
from datetime import datetime, timedelta

st.set_page_config(
    page_title="Pro Quant V28.4 - Institutional Algo Desk",
    layout="wide",
    initial_sidebar_state="collapsed"
)

def clean_html(raw_html: str) -> str:
    return "\n".join(line.lstrip() for line in raw_html.splitlines() if line.strip())

st.markdown(clean_html("""
<style>
* { box-sizing: border-box; }
html, body, .stApp { background-color: #090d16; color: #f8fafc; font-family: 'Inter', sans-serif; overflow-x: hidden !important; max-width: 100vw !important; }
.block-container { padding-top: 3.0rem !important; padding-bottom: 1.5rem !important; max-width: 98% !important; }
[data-stale="true"], .element-container, .stMarkdown, [data-testid="stAppViewBlockContainer"] * {
    opacity: 1 !important;
    transition: none !important;
    animation: none !important;
    filter: none !important;
}
.desk-spacer { height: 26px; }
.status-strip { display: grid; grid-template-columns: 1fr 1fr 1.25fr; gap: 8px; margin-bottom: 10px; width: 100%; }
.ip-badge-box { background: #0f172a; border: 1px solid #facc15; border-left: 4px solid #facc15; padding: 7px 10px; border-radius: 8px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 6px; font-size: 12.2px; color: #f8fafc; width: 100%; word-break: break-word; overflow-wrap: anywhere; }
.ai-badge-box { background: #1e1b4b; border: 1px solid #c084fc; border-left: 4px solid #4ade80; padding: 7px 10px; border-radius: 8px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 6px; font-size: 12.2px; color: #f8fafc; width: 100%; word-break: break-word; overflow-wrap: anywhere; }
.delta-badge-box { background: #0f172a; border: 1px solid #38bdf8; border-left: 4px solid #22c55e; padding: 7px 10px; border-radius: 8px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 6px; font-size: 12.2px; color: #f8fafc; width: 100%; word-break: break-word; overflow-wrap: anywhere; }
.top-bar { background: #111827; border: 1px solid #1f2937; border-bottom: 2px solid #38bdf8; padding: 12px 14px; border-radius: 10px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; width: 100%; }
.top-title { font-size: 18px; font-weight: 900; color: #38bdf8; line-height: 1.25; }
.top-sub { font-size: 12.2px; color: #94a3b8; margin-top: 3px; line-height: 1.45; }
.top-price-box { text-align: right; }
.top-price { font-size: 20px; font-weight: 900; color: #f8fafc; }
.main-grid { display: grid; grid-template-columns: 1.65fr 1fr; gap: 14px; align-items: start; width: 100%; }
.lock-banner { padding: 13px 15px; border-radius: 10px; margin-bottom: 12px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; width: 100%; }
.lock-buy { background: #052e16; border: 2px solid #22c55e; color: #4ade80; }
.lock-sell { background: #450a0a; border: 2px solid #ef4444; color: #f87171; }
.lock-wait { background: #1e293b; border: 2px dashed #64748b; color: #cbd5e1; }
.banner-title { font-size: 17px; font-weight: 900; line-height: 1.3; }
.banner-sub { font-size: 12.3px; margin-top: 4px; opacity: 0.95; line-height: 1.45; }
.banner-right { text-align: right; min-width: 145px; }
.banner-pnl { font-size: 22px; font-weight: 900; }
.sub-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 12px; width: 100%; }
.card-box { background: #111827; border: 1px solid #334155; border-radius: 10px; padding: 12px 14px; width: 100%; }
.card-title { font-size: 12.2px; font-weight: 800; color: #38bdf8; text-transform: uppercase; margin-bottom: 8px; border-bottom: 1px solid #1f2937; padding-bottom: 5px; display: flex; justify-content: space-between; flex-wrap: wrap; gap: 4px; }
.stat-row { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 4px; font-size: 12.6px; padding: 5px 0; border-bottom: 1px dashed #1f2937; }
.chart-box { background: #0c1220; border: 1px solid #334155; border-top: 3px solid #38bdf8; border-radius: 10px; padding: 10px 12px; margin-bottom: 12px; width: 100%; overflow: hidden; }
.history-panel { background: #111827; border: 1px solid #334155; border-top: 3px solid #22c55e; border-radius: 10px; padding: 12px 14px; max-height: 410px; overflow-y: auto; width: 100%; }
.bt-panel { background: #111827; border: 1px solid #334155; border-top: 3px solid #facc15; border-radius: 10px; padding: 12px 14px; height: auto; width: 100%; }
.item-card { background: #090d16; border: 1px solid #1f2937; padding: 10px 12px; border-radius: 7px; margin-bottom: 8px; font-size: 12.2px; line-height: 1.48; word-break: break-word; }
.hist-card-row { display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; }
.hist-pnl-col { text-align: right; min-width: 112px; flex-shrink: 0; }
.ic-bull { border-left: 4px solid #22c55e; }
.ic-bear { border-left: 4px solid #ef4444; }
.ic-warn { border-left: 4px solid #facc15; }
.ic-ai { border-left: 4px solid #c084fc; }
.bt-table { width: 100%; border-collapse: collapse; font-size: 12.6px; }
.bt-table td { padding: 7px 6px; border-bottom: 1px solid #1f2937; }
.bt-table tr:last-child td { border-bottom: none; background: #090d16; font-weight: 900; font-size: 13.4px; }
div.stButton > button { background-color: #1e293b !important; color: #f8fafc !important; border: 1px solid #38bdf8 !important; border-radius: 7px !important; font-weight: 700 !important; width: 100%; }
div.stButton > button:hover { background-color: #38bdf8 !important; color: #090d16 !important; }

@media (max-width: 1000px) {
    .main-grid { grid-template-columns: 1fr; }
}
@media (max-width: 768px) {
    .block-container { padding-top: 2.6rem !important; padding-left: 0.65rem !important; padding-right: 0.65rem !important; max-width: 100% !important; }
    .desk-spacer { display: none !important; }
    .status-strip { grid-template-columns: 1fr !important; gap: 6px; }
    .sub-grid { grid-template-columns: 1fr !important; gap: 10px; }
    .top-bar { flex-direction: column; align-items: flex-start; padding: 10px 12px; }
    .top-title { font-size: 15.5px; }
    .top-sub { font-size: 11.8px; }
    .top-price-box { text-align: left; width: 100%; display: flex; justify-content: space-between; align-items: center; border-top: 1px dashed #1f2937; padding-top: 6px; margin-top: 2px; }
    .top-price { font-size: 18px; }
    .lock-banner { flex-direction: column; align-items: flex-start; padding: 11px 12px; gap: 8px; }
    .banner-title { font-size: 15px; }
    .banner-sub { font-size: 11.8px; }
    .banner-right { text-align: left; width: 100%; min-width: 0; display: flex; justify-content: space-between; align-items: baseline; border-top: 1px dashed rgba(255,255,255,0.18); padding-top: 6px; }
    .banner-pnl { font-size: 19px; }
    .hist-card-row { flex-direction: column; gap: 6px; }
    .hist-pnl-col { text-align: left; width: 100%; min-width: 0; display: flex; justify-content: space-between; align-items: center; border-top: 1px dashed #1f2937; padding-top: 6px; }
    .chart-box { padding: 8px 8px; }
    .history-panel { padding: 10px 10px; max-height: 460px; }
    .bt-panel { padding: 10px 11px; }
    .bt-table { font-size: 12px; }
}
</style>
"""), unsafe_allow_html=True)

# ============================================================================
# CONSTANTS & CONFIG (ALL INTERNAL LOGIC INTACT + 200 MA SOURCE SELECTOR)
# ============================================================================
HARDCODED_DELTA_API_KEY = "7KBIKEhD3yjFWO7tmW6golXOrbnAQW"
HARDCODED_DELTA_API_SECRET = "SVGs8vtF6CpNqT0ldyLGgPskGoo7w3QJ24v2ytJqB1CWn2xZIS0U7iBcNFDb"

DELTA_TESTNET_CANDIDATES = [
    ("India Demo", "https://cdn-ind.testnet.deltaex.org"),
    ("Global Demo", "https://testnet-api.delta.exchange")
]

TF_OPTIONS = ["1m", "3m", "5m", "15m", "30m", "1h", "4h"]
TF_MINUTES_MAP = {"1m": 1, "3m": 3, "5m": 5, "15m": 15, "30m": 30, "1h": 60, "4h": 240}
HYPERLIQUID_URL = "https://api.hyperliquid.xyz/info"

MODE_LABELS = ["Alpha Core + Momentum", "Alpha Core (Clean)"]
SRC_LABELS = ["Adaptive Price", "Candle Close"]
MACRO_TYPE_LABELS = ["Type A (Standard)", "Type B (Fast)"]

delta_order_lock = threading.Lock()

def get_ist_now():
    return datetime.utcnow() + timedelta(hours=5, minutes=30)

def get_ist_time_str():
    return get_ist_now().strftime('%I:%M:%S %p')

def fetch_server_public_ip() -> str:
    for url in ["https://api.ipify.org", "https://checkip.amazonaws.com", "https://ifconfig.me/ip"]:
        try:
            r = requests.get(url, timeout=2.5)
            if r.status_code == 200 and r.text.strip():
                return r.text.strip()
        except Exception:
            continue
    return "Detecting..."

# ============================================================================
# DELTA EXCHANGE DEMO POSITION-VERIFIED EXECUTION
# ============================================================================
def get_delta_btc_product_id(base_url: str, cached_id=None) -> int:
    if cached_id:
        return int(cached_id)
    try:
        r = requests.get(base_url + "/v2/products", timeout=4.0)
        if r.status_code == 200:
            products = r.json().get("result", [])
            for sym in ["BTCUSD", "BTCUSDT"]:
                for p in products:
                    if p.get("symbol") == sym and p.get("contract_type") == "perpetual_futures":
                        return int(p["id"])
            for p in products:
                if p.get("symbol") in ["BTCUSD", "BTCUSDT"]:
                    return int(p["id"])
    except Exception:
        pass
    return 27

def generate_delta_signature(secret: str, method: str, timestamp: str, path: str, query_string: str, payload_str: str) -> str:
    message = method + timestamp + path + query_string + payload_str
    return hmac.new(secret.encode("utf-8"), message.encode("utf-8"), hashlib.sha256).hexdigest()

def _delta_signed_headers(api_key: str, api_secret: str, method: str, path: str, query_string: str = "", payload_str: str = "") -> dict:
    timestamp = str(int(time.time()))
    sig = generate_delta_signature(api_secret, method, timestamp, path, query_string, payload_str)
    return {
        "api-key": api_key,
        "timestamp": timestamp,
        "signature": sig,
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "pro-quant-v28-4-desk"
    }

def _get_live_delta_btc_position_size(base_url: str, prod_id: int, api_key: str, api_secret: str):
    path = "/v2/positions"
    query_string = "?product_id=" + str(int(prod_id))
    try:
        headers = _delta_signed_headers(api_key, api_secret, "GET", path, query_string, "")
        r = requests.get(base_url + path + query_string, headers=headers, timeout=5.0)
        if r.status_code == 200 and r.json().get("success"):
            res_data = r.json().get("result")
            if isinstance(res_data, dict):
                return int(float(res_data.get("size", 0)))
            if isinstance(res_data, list):
                total_sz = 0
                for pos in res_data:
                    if int(pos.get("product_id", -1)) == int(prod_id):
                        total_sz += int(float(pos.get("size", 0)))
                return total_sz
    except Exception:
        pass
    return None

def _submit_delta_market_order_sync(base_url: str, prod_id: int, api_key: str, api_secret: str, side: str, size: int, reduce_only: bool = False):
    path = "/v2/orders"
    body_dict = {
        "product_id": int(prod_id),
        "size": int(max(1, size)),
        "side": side.lower(),
        "order_type": "market_order"
    }
    if reduce_only:
        body_dict["reduce_only"] = True
    payload_str = json.dumps(body_dict, separators=(",", ":"))
    headers = _delta_signed_headers(api_key, api_secret, "POST", path, "", payload_str)
    return requests.post(base_url + path, data=payload_str, headers=headers, timeout=6.0)

def auto_verify_delta_demo_wallet(eng: dict):
    api_key = eng.get("delta_api_key", HARDCODED_DELTA_API_KEY).strip()
    api_secret = eng.get("delta_api_secret", HARDCODED_DELTA_API_SECRET).strip()
    path = "/v2/wallet/balances"
    last_err = "🔴 Delta Connection Failed"

    for env_label, base_url in DELTA_TESTNET_CANDIDATES:
        try:
            headers = _delta_signed_headers(api_key, api_secret, "GET", path, "", "")
            r = requests.get(base_url + path, headers=headers, timeout=5.0)
            if r.status_code == 200 and r.json().get("success"):
                prod_id = get_delta_btc_product_id(base_url, eng.get("delta_product_id"))
                eng["delta_base_url"] = base_url
                eng["delta_product_id"] = prod_id
                bals = r.json().get("result", [])
                usdt_bal = 0.0
                for b in bals:
                    if b.get("asset_symbol") in ["USDT", "USD", "BTC"]:
                        usdt_bal = max(usdt_bal, float(b.get("available_balance", 0.0)))
                live_pos = _get_live_delta_btc_position_size(base_url, prod_id, api_key, api_secret)
                pos_txt = (" | Pos: " + format(live_pos, "+d")) if live_pos is not None else ""
                eng["delta_last_status"] = "🟢 " + env_label + " OK (Bal: $" + format(usdt_bal, ",.1f") + pos_txt + ")"
                return
            else:
                last_err = "🔴 " + env_label + " (" + str(r.status_code) + "): " + r.text[:48]
        except Exception as e:
            last_err = "🔴 " + env_label + " Err: " + str(e)[:40]
    eng["delta_last_status"] = last_err

def execute_delta_entry_and_exit(eng: dict, action_kind: str, direction: str, target_lot: int, close_prev_lot: int = 0, note: str = ""):
    if not eng.get("delta_enabled", True):
        return
    api_key = eng.get("delta_api_key", HARDCODED_DELTA_API_KEY).strip()
    api_secret = eng.get("delta_api_secret", HARDCODED_DELTA_API_SECRET).strip()

    def _run_serialized():
        with delta_order_lock:
            primary_url = eng.get("delta_base_url", "https://cdn-ind.testnet.deltaex.org")
            urls_to_try = [primary_url] + [u for _, u in DELTA_TESTNET_CANDIDATES if u != primary_url]
            active_url = primary_url
            prod_id = get_delta_btc_product_id(active_url, eng.get("delta_product_id"))

            for u in urls_to_try:
                pid_try = prod_id if u == primary_url else get_delta_btc_product_id(u)
                chk = _get_live_delta_btc_position_size(u, pid_try, api_key, api_secret)
                if chk is not None:
                    active_url = u
                    prod_id = pid_try
                    eng["delta_base_url"] = active_url
                    eng["delta_product_id"] = prod_id
                    break

            ist_now = get_ist_time_str()

            if action_kind in ("CLOSE_ONLY", "FLIP"):
                live_pos = _get_live_delta_btc_position_size(active_url, prod_id, api_key, api_secret)
                if live_pos is not None and live_pos != 0:
                    close_side = "sell" if live_pos > 0 else "buy"
                    close_qty = abs(live_pos)
                    res_c = _submit_delta_market_order_sync(active_url, prod_id, api_key, api_secret, close_side, close_qty, reduce_only=True)
                    if res_c.status_code != 200 or not res_c.json().get("success"):
                        _submit_delta_market_order_sync(active_url, prod_id, api_key, api_secret, close_side, close_qty, reduce_only=False)
                    time.sleep(0.5)
                elif close_prev_lot > 0 and live_pos is None:
                    prev_side = "sell" if direction == "BUY" else "buy"
                    _submit_delta_market_order_sync(active_url, prod_id, api_key, api_secret, prev_side, close_prev_lot, reduce_only=True)
                    time.sleep(0.4)

            if action_kind == "CLOSE_ONLY":
                final_pos = _get_live_delta_btc_position_size(active_url, prod_id, api_key, api_secret)
                pos_lbl = ("Pos:" + format(final_pos, "+d")) if final_pos is not None else "Closed"
                eng["delta_last_status"] = "🟢 Delta EXIT OK (" + pos_lbl + ") @ " + ist_now + " [" + note + "]"
                return

            open_side = "buy" if direction == "BUY" else "sell"
            req_size = int(max(1, target_lot))
            res_o = _submit_delta_market_order_sync(active_url, prod_id, api_key, api_secret, open_side, req_size, reduce_only=False)
            if res_o.status_code == 200 and res_o.json().get("success"):
                ord_id = str(res_o.json().get("result", {}).get("id", "OK"))
                time.sleep(0.4)
                actual_pos = _get_live_delta_btc_position_size(active_url, prod_id, api_key, api_secret)
                pos_str = ("Pos:" + format(actual_pos, "+d")) if actual_pos is not None else ("Req:" + str(req_size))
                eng["delta_last_status"] = "🟢 " + open_side.upper() + " " + str(req_size) + "L (" + pos_str + ") [#" + ord_id + "] @ " + ist_now
            else:
                eng["delta_last_status"] = "🔴 Delta (" + str(res_o.status_code) + "): " + res_o.text[:50]

    threading.Thread(target=_run_serialized, daemon=True).start()

# ============================================================================
# SOUND SYNTHESIZER & GEMINI MODEL DISCOVERY
# ============================================================================
def create_sound_b64(tone_type="BULL"):
    sample_rate = 22050
    buf = io.BytesIO()
    if tone_type == "BULL":
        notes = [(784, 0.13), (0, 0.03), (1046, 0.15), (0, 0.03), (1318, 0.22)]
    elif tone_type == "BEAR":
        notes = [(659, 0.14), (0, 0.03), (523, 0.14), (0, 0.03), (392, 0.24)]
    elif tone_type == "TRAIL":
        notes = [(880, 0.10), (0, 0.03), (1175, 0.16)]
    else:
        notes = [(987, 0.12), (0, 0.03), (659, 0.12), (0, 0.03), (440, 0.22)]
    with wave.open(buf, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for freq, dur in notes:
            n_samples = int(sample_rate * dur)
            for i in range(n_samples):
                val = 0 if freq == 0 else int(15000.0 * (1.0 - (i / n_samples) * 0.5) * math.sin(2.0 * math.pi * freq * (i / sample_rate)))
                frames.extend(struct.pack('<h', val))
        wf.writeframes(bytes(frames))
    return base64.b64encode(buf.getvalue()).decode('ascii')

def score_model_priority(model_name: str) -> tuple:
    tier = 0 if ("pro" in model_name and "vision" not in model_name) else (
        1 if "exp" in model_name else (
            2 if ("flash" in model_name and "lite" not in model_name and "8b" not in model_name) else 3
        )
    )
    gen = 0 if "2.5" in model_name else (1 if "2.0" in model_name else (2 if "1.5" in model_name else 3))
    is_dated = 1 if re.search(r"-\d{3,4}", model_name) else 0
    return (tier, gen, is_dated, model_name)

def fetch_available_api_models(api_key):
    default_models = ["gemini-2.5-pro", "gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-pro", "gemini-1.5-flash"]
    if not api_key:
        return default_models
    try:
        r = requests.get("https://generativelanguage.googleapis.com/v1beta/models?key=" + api_key, timeout=4.0)
        if r.status_code == 200:
            discovered = []
            skip_kw = ["embedding", "aqa", "imagen", "veo", "tts", "audio", "vision", "robotics", "computer-use", "learnlm"]
            for m in r.json().get("models", []):
                name = m.get("name", "").replace("models/", "")
                if "generateContent" in m.get("supportedGenerationMethods", []) and "gemini" in name:
                    if not any(kw in name for kw in skip_kw):
                        discovered.append(name)
            if discovered:
                discovered.sort(key=score_model_priority)
                return discovered
    except Exception:
        pass
    return default_models

def build_auto_model_queue(eng: dict) -> list:
    default_p = ["gemini-2.5-pro", "gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-pro", "gemini-1.5-flash"]
    avail = sorted(eng.get("available_models", []), key=score_model_priority)
    queue = []
    for m in avail + default_p:
        if m and m not in queue:
            queue.append(m)
    return queue

def parse_ai_json_safely(raw_text: str):
    try:
        cleaned = re.sub(r"```json|```", "", raw_text).strip()
        s, e = cleaned.find("{"), cleaned.rfind("}")
        if s != -1 and e != -1:
            return json.loads(cleaned[s:e+1])
    except Exception:
        pass
    return None

# ============================================================================
# AI LOT SIZING ENGINE (STEALTH LABELS)
# ============================================================================
def quant_lot_sizer(new_dir: str, loss_streak: int, deficit_pts: float, er_val: float, box_size: float, max_mult: int) -> tuple:
    if max_mult <= 1 or deficit_pts <= 0.0:
        return 1, "✅ स्टैंडर्ड 1x Base Lot (कोई पेंडिंग लॉस नहीं या 1x फिक्स मोड सक्रिय)।"
    est_win = max(60.0, box_size * 0.9)
    needed = math.ceil(deficit_pts / est_win)
    er_boost = 1.15 if er_val >= 0.30 else (0.85 if er_val < 0.15 else 1.0)
    final_m = max(1, min(max_mult, int(round(max(2, needed) * er_boost))))
    msg = (
        "⚡ AI रिकवरी लॉट (" + str(final_m) + "x / Max " + str(max_mult) + "x): "
        "पेंडिंग लॉस (-" + format(deficit_pts, ".0f") + "p, Streak #" + str(loss_streak) + ") "
        "और सिग्नल इंडेक्स (" + format(er_val, ".2f") + ") के अनुसार क्वांटिटी सेट की गई।"
    )
    return final_m, msg

def decide_lot_multiplier_with_ai(eng: dict, new_dir: str, loss_streak: int, deficit_pts: float) -> tuple:
    cfg = eng["cfg"]
    max_mult = max(1, int(cfg.get("max_lot_mult", 3)))
    rk = eng.get("renko", {})
    er_val = float(rk.get("er", 0.25))
    box_size = float(rk.get("box_size", 150.0))

    if max_mult <= 1 or deficit_pts <= 0.0:
        return 1, "✅ प्रॉफिट रीसेट / 1x फिक्स मोड — 1x Base Lot सेट किया गया।"

    api_key = eng.get("api_key", "").strip()
    if not api_key:
        return quant_lot_sizer(new_dir, loss_streak, deficit_pts, er_val, box_size, max_mult)

    tf_now = cfg.get("timeframe", "5m")
    stk_now = rk.get("brick_streak", 1)
    prompt = (
        "You are the Risk & Lot-Sizing Brain for an automated BTCUSDT quantitative trading bot.\n"
        "A confirmed " + new_dir + " signal has triggered on timeframe " + tf_now + ".\n"
        "Decide lot_multiplier between 1 and " + str(max_mult) + " (inclusive) to recover past losses cleanly:\n"
        "- Pending Unrecovered Deficit: -" + format(deficit_pts, ".1f") + " pts (Loss Streak: " + str(loss_streak) + ")\n"
        "- Unit Scale: " + format(box_size, ".1f") + " pts | Signal Index: " + format(er_val, ".2f") + " | Sequence: #" + str(stk_now) + "\n"
        "Do NOT mention indicator names in sizing_reason.\n"
        'Return ONLY JSON: {"lot_multiplier": int, "sizing_reason": "Short 1-line Hindi explanation"}'
    )
    payload = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.15, "maxOutputTokens": 180}}
    for mod in build_auto_model_queue(eng):
        try:
            url = "https://generativelanguage.googleapis.com/v1beta/models/" + mod + ":generateContent?key=" + api_key
            r = requests.post(url, json=payload, timeout=5.0)
            if r.status_code == 200:
                parsed = parse_ai_json_safely(r.json()["candidates"][0]["content"]["parts"][0]["text"].strip())
                if parsed and "lot_multiplier" in parsed:
                    eng["active_ai_model"] = "🟢 " + mod
                    m = max(1, min(max_mult, int(parsed["lot_multiplier"])))
                    rsn = str(parsed.get("sizing_reason", "")).strip()
                    if rsn:
                        return m, "🤖 AI Lot Brain (" + str(m) + "x | " + mod + "): " + rsn
        except Exception:
            continue
    return quant_lot_sizer(new_dir, loss_streak, deficit_pts, er_val, box_size, max_mult)

# ============================================================================
# HYPERLIQUID DATA + CORE QUANT ENGINE (WITH 200 MA CANDLE OR RENKO SOURCE)
# ============================================================================
def fetch_live_btc_price():
    try:
        r = requests.post(HYPERLIQUID_URL, json={"type": "allMids"}, timeout=2.5)
        if r.status_code == 200:
            mids = r.json()
            if isinstance(mids, dict) and "BTC" in mids:
                return float(mids["BTC"])
    except Exception:
        pass
    try:
        r2 = requests.post(HYPERLIQUID_URL, json={"type": "l2Book", "coin": "BTC"}, timeout=2.5)
        if r2.status_code == 200:
            levels = r2.json().get("levels", [])
            if len(levels) >= 2 and levels[0] and levels[1]:
                return (float(levels[0][0]["px"]) + float(levels[1][0]["px"])) / 2.0
    except Exception as e:
        return str(e)
    return None

def compute_wilder_atr(highs: list, lows: list, closes: list, period: int) -> list:
    n = len(closes)
    if n == 0:
        return []
    tr = [highs[0] - lows[0]]
    for i in range(1, n):
        tr.append(max(highs[i] - lows[i], abs(highs[i] - closes[i - 1]), abs(lows[i] - closes[i - 1])))
    atr = [None] * n
    p = max(1, int(period))
    if n < p:
        run_sum = 0.0
        for i in range(n):
            run_sum += tr[i]
            atr[i] = run_sum / (i + 1)
        return atr
    first_rma = sum(tr[:p]) / float(p)
    for i in range(p - 1):
        atr[i] = sum(tr[:i + 1]) / float(i + 1)
    atr[p - 1] = first_rma
    for i in range(p, n):
        atr[i] = (atr[i - 1] * (p - 1) + tr[i]) / float(p)
    return atr

def compute_gaussian_filter(closes: list, length: int) -> list:
    n = len(closes)
    if n == 0:
        return []
    w = (2.0 * math.pi) / float(max(2, length))
    b = (1.0 - math.cos(w)) / (1.41421356 - 1.0)
    a = -b + math.sqrt(b * b + 2.0 * b)
    a2 = a * a
    om_a = 1.0 - a
    om_a2 = om_a * om_a

    g = [closes[0]] * n
    for i in range(1, n):
        g1 = g[i - 1]
        g2 = g[i - 2] if i >= 2 else closes[i]
        g[i] = a2 * closes[i] + 2.0 * om_a * g1 - om_a2 * g2
    return g

def fetch_renko_kama_engine(cfg: dict):
    try:
        tf = cfg["timeframe"]
        tf_min = TF_MINUTES_MAP.get(tf, 5)
        now_ms = int(time.time() * 1000)

        bars_to_fetch = 1600 if tf_min <= 15 else (1100 if tf_min <= 60 else 700)
        start_ms = now_ms - (bars_to_fetch * tf_min * 60 * 1000)

        r_tf = requests.post(
            HYPERLIQUID_URL,
            json={"type": "candleSnapshot", "req": {"coin": "BTC", "interval": tf, "startTime": start_ms, "endTime": now_ms}},
            timeout=6.0
        )
        if r_tf.status_code != 200:
            return {"error": "Data Feed HTTP " + str(r_tf.status_code)}

        raw_bars = r_tf.json()
        if not isinstance(raw_bars, list) or len(raw_bars) < 35:
            return {"error": "पर्याप्त डेटा नहीं मिला (" + tf + ")"}

        closed_bars = raw_bars[:-1]
        opens = [float(b["o"]) for b in closed_bars]
        highs = [float(b["h"]) for b in closed_bars]
        lows = [float(b["l"]) for b in closed_bars]
        closes = [float(b["c"]) for b in closed_bars]
        bar_times = [int(b["t"]) for b in closed_bars]
        n = len(closes)

        daily_atr_map = []
        atr_period = max(1, int(cfg["atr_period"]))
        try:
            d_days = max(35, int((now_ms - start_ms) / 86400000) + atr_period + 15)
            d_start = now_ms - (d_days * 86400 * 1000)
            r_d = requests.post(
                HYPERLIQUID_URL,
                json={"type": "candleSnapshot", "req": {"coin": "BTC", "interval": "1d", "startTime": d_start, "endTime": now_ms}},
                timeout=5.0
            )
            if r_d.status_code == 200:
                d_bars = r_d.json()
                if isinstance(d_bars, list) and len(d_bars) >= atr_period + 2:
                    d_h = [float(b["h"]) for b in d_bars]
                    d_l = [float(b["l"]) for b in d_bars]
                    d_c = [float(b["c"]) for b in d_bars]
                    d_atr = compute_wilder_atr(d_h, d_l, d_c, atr_period)
                    for idx_d in range(len(d_bars) - 1):
                        end_ts_d = int(d_bars[idx_d]["t"]) + 86400 * 1000
                        if d_atr[idx_d] is not None:
                            daily_atr_map.append((end_ts_d, d_atr[idx_d]))
        except Exception:
            pass

        atr14_arr = compute_wilder_atr(highs, lows, closes, 14)
        smooth_arr = compute_gaussian_filter(closes, int(cfg["gauss_period"]))

        use_ma_flt = bool(cfg.get("use_macro_ma", True))
        ma_len = max(10, int(cfg.get("macro_ma_len", 200)))
        ma_type_lbl = cfg.get("macro_ma_type", MACRO_TYPE_LABELS[0])
        ma_src_lbl = cfg.get("macro_ma_src", SRC_LABELS[1])
        ma_is_ema = (ma_type_lbl == MACRO_TYPE_LABELS[1])
        ma_k = 2.0 / float(ma_len + 1)

        use_auto_box = bool(cfg["use_auto_box"])
        range_div = max(1.0, float(cfg["range_divisor"]))
        manual_box = max(1.0, float(cfg["manual_box"]))
        st_factor = max(1.0, float(cfg["st_factor"]))
        use_gauss = bool(cfg["use_gaussian"])

        kama_src_type = cfg["kama_src_type"]
        kama_len = max(5, int(cfg["kama_len"]))
        use_kama_er = bool(cfg["use_kama_er"])
        min_kama_er = float(cfg["min_kama_er"])

        sig_mode = cfg["sig_mode"]
        use_streak_flt = bool(cfg["use_streak_filter"])
        max_brick_streak = int(cfg["max_brick_streak"])

        use_tpsl = bool(cfg["use_tpsl_engine"])
        tp1_bricks = float(cfg["tp1_bricks"])
        tp2_bricks = float(cfg["tp2_bricks"])
        sl_bricks = float(cfg["sl_bricks"])
        use_trail_tp2 = bool(cfg["use_trail_beyond_tp2"])
        trail_lock_bricks = float(cfg["trail_lock_bricks"])
        anti_wick_sl = bool(cfg["anti_wick_sl"])
        brok_pts = float(cfg["brok_pts"])

        base_lot_int = max(1, int(cfg.get("base_lot", 1)))
        max_lot_mult = max(1, int(cfg.get("max_lot_mult", 3)))

        brick_top = closes[0]
        brick_bot = closes[0] - manual_box
        brick_dir = 1
        brick_streak = 1

        support_band = None
        resistance_band = None
        st_trend = 1

        ksrc_hist = []
        kama = None
        fast_sc = 2.0 / 3.0
        slow_sc = 2.0 / 31.0

        ma_src_hist = []
        ma_run_sum = 0.0
        ma_val = closes[0]

        trade_dir = 0
        entry_bar = 0
        entry_price = 0.0
        tp1_price = 0.0
        tp2_price = 0.0
        stop_price = 0.0
        hard_stop_price = 0.0
        max_fav_price = 0.0
        locked_tp1_pts = 0.0
        locked_tp2_pts = 0.0
        locked_sl_pts = 0.0
        tp1_reached = False
        tp2_reached = False

        total_wins = 0
        total_losses = 0
        tp2_runner_hits = 0
        blocked_signals = 0
        gross_profit = 0.0
        gross_loss = 0.0
        total_brok = 0.0

        pending_flip_buy = False
        pending_flip_sell = False

        sim_loss_streak = 0
        sim_deficit_pts = 0.0
        trade_records = []
        chart_points = []

        last_sig_bar_ts = 0
        last_sig_dir = None
        last_sig_price = closes[-1]
        last_sig_time_str = ""
        last_sig_kind = ""

        d_ptr = 0
        cur_macro_atr = None

        last_box_size = manual_box
        last_rclose = closes[0]
        last_st_line = closes[0]
        last_kama = closes[0]
        last_er = 0.0
        last_er_ok = True
        last_kama_bull = False
        last_kama_bear = False
        last_ma_val = closes[0]
        last_ma_bull = True
        last_ma_bear = True

        def _update_deficit(raw_pnl_pts: float, lot_m: int):
            nonlocal sim_loss_streak, sim_deficit_pts
            w_pts = round(raw_pnl_pts * lot_m, 1)
            if raw_pnl_pts < 0:
                sim_loss_streak += 1
                sim_deficit_pts = round(sim_deficit_pts + abs(w_pts), 1)
            else:
                sim_deficit_pts = round(max(0.0, sim_deficit_pts - w_pts), 1)
                if sim_deficit_pts <= 0.0:
                    sim_loss_streak = 0
                    sim_deficit_pts = 0.0

        for i in range(n):
            o_bar, h_bar, l_bar, c_bar = opens[i], highs[i], lows[i], closes[i]
            t_ms = bar_times[i]

            while d_ptr < len(daily_atr_map) and daily_atr_map[d_ptr][0] <= t_ms:
                cur_macro_atr = daily_atr_map[d_ptr][1]
                d_ptr += 1

            safe_range = cur_macro_atr if cur_macro_atr is not None else ((atr14_arr[i] or 50.0) * 10.0)
            calc_auto_box = safe_range / range_div
            box_size = max(calc_auto_box if use_auto_box else manual_box, 0.2)

            eval_price = (c_bar * 0.70 + smooth_arr[i] * 0.30) if use_gauss else c_bar

            brick_step_up = False
            brick_step_dn = False

            if i == 0:
                brick_top = c_bar
                brick_bot = c_bar - box_size
                brick_dir = 1
                brick_streak = 1
            else:
                if eval_price >= brick_top + box_size:
                    steps = int(math.floor((eval_price - brick_top) / box_size))
                    brick_top = brick_top + (steps * box_size)
                    brick_bot = brick_top - box_size
                    brick_step_up = True
                    if brick_dir == -1:
                        brick_streak = steps
                    else:
                        brick_streak += steps
                    brick_dir = 1
                elif eval_price <= brick_bot - box_size:
                    steps = int(math.floor((brick_bot - eval_price) / box_size))
                    brick_bot = brick_bot - (steps * box_size)
                    brick_top = brick_bot + box_size
                    brick_step_dn = True
                    if brick_dir == 1:
                        brick_streak = steps
                    else:
                        brick_streak += steps
                    brick_dir = -1

            r_close = brick_top if brick_dir == 1 else brick_bot

            # Macro MA computation on selected source (Adaptive Price / rClose OR Candle Close)
            m_src = r_close if ma_src_lbl == SRC_LABELS[0] else c_bar
            ma_src_hist.append(m_src)
            if ma_is_ema:
                ma_val = m_src if i == 0 else (m_src * ma_k + ma_val * (1.0 - ma_k))
            else:
                ma_run_sum += m_src
                if i >= ma_len:
                    ma_run_sum -= ma_src_hist[i - ma_len]
                    ma_val = ma_run_sum / float(ma_len)
                else:
                    ma_val = ma_run_sum / float(i + 1)

            band_dist = box_size * st_factor
            raw_sup = r_close - band_dist
            raw_res = r_close + band_dist

            prev_trend = st_trend
            prev_sup = support_band
            prev_res = resistance_band

            if prev_sup is None:
                support_band = raw_sup
            elif prev_trend == 1:
                support_band = raw_sup if (brick_dir == 1 and raw_sup > prev_sup) else prev_sup
            else:
                support_band = raw_sup

            if prev_res is None:
                resistance_band = raw_res
            elif prev_trend == -1:
                resistance_band = raw_res if (brick_dir == -1 and raw_res < prev_res) else prev_res
            else:
                resistance_band = raw_res

            if prev_trend == -1 and brick_dir == 1 and prev_res is not None and r_close > prev_res:
                st_trend = 1
                support_band = r_close - band_dist
            elif prev_trend == 1 and brick_dir == -1 and prev_sup is not None and r_close < prev_sup:
                st_trend = -1
                resistance_band = r_close + band_dist
            else:
                st_trend = prev_trend

            st_line = support_band if st_trend == 1 else resistance_band
            st_flip_buy = (i > 0) and (st_trend == 1 and prev_trend == -1)
            st_flip_sell = (i > 0) and (st_trend == -1 and prev_trend == 1)

            if st_flip_buy or st_flip_sell:
                brick_streak = 1

            k_src = r_close if kama_src_type == SRC_LABELS[0] else c_bar
            ksrc_hist.append(k_src)

            prev_k_len = ksrc_hist[i - kama_len] if i >= kama_len else k_src
            change_amt = abs(k_src - prev_k_len)
            vol_sum = 0.0
            start_v = max(0, i - kama_len + 1)
            for j in range(start_v, i + 1):
                prev_j = ksrc_hist[j - 1] if j >= 1 else ksrc_hist[j]
                vol_sum += abs(ksrc_hist[j] - prev_j)
            er = (change_amt / vol_sum) if vol_sum != 0.0 else 0.0
            sc = (er * (fast_sc - slow_sc) + slow_sc) ** 2

            prev_kama = kama if kama is not None else k_src
            if i == 0:
                kama = k_src
            else:
                kama = prev_kama + sc * (k_src - prev_kama)

            er_ok = (not use_kama_er) or (er >= min_kama_er)
            kama_bull = (c_bar > kama) and (kama > prev_kama) and er_ok
            kama_bear = (c_bar < kama) and (kama < prev_kama) and er_ok

            # 200 MA Directional Filter: BUY only above MA, SELL only below MA
            ma_ready = (not use_ma_flt) or (i >= ma_len - 1)
            ma_bull_ok = (not use_ma_flt) or (ma_ready and c_bar > ma_val)
            ma_bear_ok = (not use_ma_flt) or (ma_ready and c_bar < ma_val)

            if st_flip_buy:
                if pending_flip_sell:
                    blocked_signals += 1
                pending_flip_buy = True
                pending_flip_sell = False
            if st_flip_sell:
                if pending_flip_buy:
                    blocked_signals += 1
                pending_flip_sell = True
                pending_flip_buy = False
            if st_trend == -1 and pending_flip_buy:
                pending_flip_buy = False
                blocked_signals += 1
            if st_trend == 1 and pending_flip_sell:
                pending_flip_sell = False
                blocked_signals += 1

            raw_flip_buy = pending_flip_buy and st_trend == 1 and kama_bull and (c_bar > o_bar)
            raw_flip_sell = pending_flip_sell and st_trend == -1 and kama_bear and (c_bar < o_bar)

            trig_flip_buy = raw_flip_buy and ma_bull_ok
            trig_flip_sell = raw_flip_sell and ma_bear_ok

            allow_step = (sig_mode == MODE_LABELS[0])
            streak_ok = (not use_streak_flt) or (brick_streak <= max_brick_streak)
            trig_step_buy = allow_step and (not trig_flip_buy) and st_trend == 1 and brick_step_up and kama_bull and (c_bar > o_bar) and streak_ok and ma_bull_ok
            trig_step_sell = allow_step and (not trig_flip_sell) and st_trend == -1 and brick_step_dn and kama_bear and (c_bar < o_bar) and streak_ok and ma_bear_ok

            dt_ist = datetime.utcfromtimestamp(t_ms / 1000.0) + timedelta(hours=5, minutes=30)
            b_ist_short = dt_ist.strftime('%d %b %I:%M %p') if tf_min >= 15 else dt_ist.strftime('%I:%M %p')
            b_ist_full = dt_ist.strftime('%d %b %I:%M:%S %p') if tf_min >= 15 else dt_ist.strftime('%I:%M:%S %p')

            algo_buy_trig = False
            algo_sell_trig = False

            if not use_tpsl:
                if trade_dir != 0 and trade_records and "ACTIVE" in trade_records[-1]["status"]:
                    cur_tr = trade_records[-1]
                    fav_px = h_bar if trade_dir == 1 else l_bar
                    cur_fav = (fav_px - entry_price) if trade_dir == 1 else (entry_price - fav_px)
                    cur_tr["peak_pts"] = round(max(cur_tr["peak_pts"], cur_fav), 1)
                    cur_tr["live_pts"] = round((c_bar - entry_price) if trade_dir == 1 else (entry_price - c_bar), 1)
                    cur_tr["weighted_pts"] = round(cur_tr["live_pts"] * cur_tr["lot_mult"], 1)

                if trade_dir == 1 and raw_flip_sell and (not ma_bear_ok):
                    if trade_records and "ACTIVE" in trade_records[-1]["status"]:
                        prev_tr = trade_records[-1]
                        pnl_pts = c_bar - entry_price
                        total_brok += brok_pts
                        if pnl_pts >= 0:
                            total_wins += 1
                            gross_profit += pnl_pts
                        else:
                            total_losses += 1
                            gross_loss += abs(pnl_pts)
                        prev_tr["live_pts"] = round(pnl_pts, 1)
                        prev_tr["weighted_pts"] = round(pnl_pts * prev_tr["lot_mult"], 1)
                        prev_tr["close_time"] = b_ist_full
                        prev_tr["status"] = "TREND EXIT @ $" + format(c_bar, ",.1f") + " (" + b_ist_short + ")"
                        prev_tr["exit_reason"] = "ट्रेंड पलटने पर सुरक्षित एग्जिट (" + format(pnl_pts, "+.1f") + "p) — विपरीत एंट्री मैक्रो फ़िल्टर से रुकी।"
                        _update_deficit(pnl_pts, prev_tr["lot_mult"])
                    trade_dir = 0
                elif trade_dir == -1 and raw_flip_buy and (not ma_bull_ok):
                    if trade_records and "ACTIVE" in trade_records[-1]["status"]:
                        prev_tr = trade_records[-1]
                        pnl_pts = entry_price - c_bar
                        total_brok += brok_pts
                        if pnl_pts >= 0:
                            total_wins += 1
                            gross_profit += pnl_pts
                        else:
                            total_losses += 1
                            gross_loss += abs(pnl_pts)
                        prev_tr["live_pts"] = round(pnl_pts, 1)
                        prev_tr["weighted_pts"] = round(pnl_pts * prev_tr["lot_mult"], 1)
                        prev_tr["close_time"] = b_ist_full
                        prev_tr["status"] = "TREND EXIT @ $" + format(c_bar, ",.1f") + " (" + b_ist_short + ")"
                        prev_tr["exit_reason"] = "ट्रेंड पलटने पर सुरक्षित एग्जिट (" + format(pnl_pts, "+.1f") + "p) — विपरीत एंट्री मैक्रो फ़िल्टर से रुकी।"
                        _update_deficit(pnl_pts, prev_tr["lot_mult"])
                    trade_dir = 0

                if trig_flip_buy or trig_flip_sell:
                    is_new_buy = trig_flip_buy
                    if is_new_buy:
                        pending_flip_buy = False
                    else:
                        pending_flip_sell = False

                    if (is_new_buy and trade_dir != 1) or ((not is_new_buy) and trade_dir != -1):
                        algo_buy_trig = is_new_buy
                        algo_sell_trig = not is_new_buy
                        sig_dir = "BUY" if is_new_buy else "SELL"

                        if trade_dir != 0 and trade_records and "ACTIVE" in trade_records[-1]["status"]:
                            prev_tr = trade_records[-1]
                            pnl_pts = (c_bar - entry_price) if trade_dir == 1 else (entry_price - c_bar)
                            total_brok += brok_pts
                            if pnl_pts >= 0:
                                total_wins += 1
                                gross_profit += pnl_pts
                            else:
                                total_losses += 1
                                gross_loss += abs(pnl_pts)
                            prev_tr["live_pts"] = round(pnl_pts, 1)
                            prev_tr["weighted_pts"] = round(pnl_pts * prev_tr["lot_mult"], 1)
                            prev_tr["close_time"] = b_ist_full
                            prev_tr["status"] = "REVERSED TO " + sig_dir + " @ $" + format(c_bar, ",.1f") + " (" + b_ist_short + ")"
                            prev_tr["exit_reason"] = "विपरीत " + sig_dir + " सिग्नल पर $" + format(c_bar, ",.1f") + " पर बंद (" + format(pnl_pts, "+.1f") + "p)"
                            _update_deficit(pnl_pts, prev_tr["lot_mult"])

                        l_mult, l_rsn = quant_lot_sizer(sig_dir, sim_loss_streak, sim_deficit_pts, er, box_size, max_lot_mult)
                        trade_dir = 1 if is_new_buy else -1
                        entry_bar = i
                        entry_price = c_bar
                        last_sig_bar_ts = t_ms
                        last_sig_dir = sig_dir
                        last_sig_price = c_bar
                        last_sig_time_str = b_ist_full
                        last_sig_kind = "CORE SIGNAL"

                        trade_records.append({
                            "open_ts": t_ms / 1000.0,
                            "bar_ts": t_ms,
                            "open_time": b_ist_full,
                            "close_time": "",
                            "type": sig_dir,
                            "sig_kind": "CORE SIGNAL",
                            "entry": round(c_bar, 1),
                            "tp1": 0.0, "tp2": 0.0, "sl": round(st_line, 1), "hard_sl": 0.0,
                            "tp1_hit": False, "tp2_hit": False,
                            "box_at_entry": round(box_size, 1),
                            "lot_mult": l_mult,
                            "lot_size": base_lot_int * l_mult,
                            "lot_reason": l_rsn,
                            "live_pts": 0.0, "weighted_pts": 0.0, "peak_pts": 0.0,
                            "status": "ACTIVE (SIGNAL MODE)",
                            "entry_reason": "🔥 CORE SIGNAL " + sig_dir + " (Unit: $" + format(box_size, ".0f") + " | Idx: " + format(er, ".2f") + ")",
                            "exit_reason": "चालू है — विपरीत सिग्नल आने पर बंद होगा (Base: $" + format(st_line, ",.1f") + ")"
                        })
            else:
                if trade_dir != 0 and i > entry_bar and trade_records and "ACTIVE" in trade_records[-1]["status"]:
                    cur_tr = trade_records[-1]
                    max_fav_price = max(max_fav_price, h_bar) if trade_dir == 1 else min(max_fav_price, l_bar)
                    cur_fav = (max_fav_price - entry_price) if trade_dir == 1 else (entry_price - max_fav_price)
                    cur_tr["peak_pts"] = round(max(cur_tr["peak_pts"], cur_fav), 1)
                    cur_tr["live_pts"] = round((c_bar - entry_price) if trade_dir == 1 else (entry_price - c_bar), 1)
                    cur_tr["weighted_pts"] = round(cur_tr["live_pts"] * cur_tr["lot_mult"], 1)

                    hit_tp1_now = (not tp1_reached) and ((h_bar >= tp1_price) if trade_dir == 1 else (l_bar <= tp1_price))
                    if hit_tp1_now:
                        tp1_reached = True
                        cur_tr["tp1_hit"] = True
                        total_wins += 1
                        gross_profit += locked_tp1_pts
                        total_brok += brok_pts
                        stop_price = (entry_price - box_size * 0.25) if trade_dir == 1 else (entry_price + box_size * 0.25)
                        cur_tr["sl"] = round(stop_price, 1)
                        cur_tr["exit_reason"] = "✅ TP1 (+" + format(locked_tp1_pts, ".1f") + "p) हिट! SL सुरक्षित होकर $" + format(stop_price, ",.1f") + " पर आया — TP2 रनर चालू..."

                    hit_tp2_now = tp1_reached and (not tp2_reached) and ((h_bar >= tp2_price) if trade_dir == 1 else (l_bar <= tp2_price))
                    if hit_tp2_now:
                        tp2_reached = True
                        cur_tr["tp2_hit"] = True
                        tp2_runner_hits += 1
                        if not use_trail_tp2:
                            bonus_pts = max(0.0, locked_tp2_pts - locked_tp1_pts)
                            gross_profit += bonus_pts * 0.6
                            eff_pts = round(locked_tp1_pts + bonus_pts * 0.6, 1)
                            cur_tr["live_pts"] = round(locked_tp2_pts, 1)
                            cur_tr["weighted_pts"] = round(eff_pts * cur_tr["lot_mult"], 1)
                            cur_tr["close_time"] = b_ist_full
                            cur_tr["status"] = "🎯 TP2 HIT @ $" + format(tp2_price, ",.1f") + " (" + b_ist_short + ")"
                            cur_tr["exit_reason"] = "🎯 TP2 टारगेट (+" + format(locked_tp2_pts, ".1f") + "p) पूरा!"
                            _update_deficit(eff_pts, cur_tr["lot_mult"])
                            trade_dir = 0
                        else:
                            lock_floor = (tp2_price - box_size * 0.35) if trade_dir == 1 else (tp2_price + box_size * 0.35)
                            stop_price = max(stop_price, lock_floor) if trade_dir == 1 else min(stop_price, lock_floor)
                            cur_tr["sl"] = round(stop_price, 1)
                            cur_tr["exit_reason"] = "🚀 TP2 (+" + format(locked_tp2_pts, ".1f") + "p) पार! प्रॉफिट ट्रेलिंग चालू (SL: $" + format(stop_price, ",.1f") + ")"

                    if trade_dir != 0 and tp2_reached and use_trail_tp2:
                        gap_dist = box_size * trail_lock_bricks
                        brick_trail = (r_close - gap_dist) if trade_dir == 1 else (r_close + gap_dist)
                        peak_trail = (max_fav_price - gap_dist * 1.15) if trade_dir == 1 else (max_fav_price + gap_dist * 1.15)
                        cand_trail = max(brick_trail, peak_trail) if trade_dir == 1 else min(brick_trail, peak_trail)
                        stop_price = max(stop_price, cand_trail) if trade_dir == 1 else min(stop_price, cand_trail)
                        cur_tr["sl"] = round(stop_price, 1)

                        hit_trail_sl = (l_bar <= stop_price) if trade_dir == 1 else (h_bar >= stop_price)
                        st_reversed = (st_trend == -1) if trade_dir == 1 else (st_trend == 1)
                        if (hit_trail_sl or st_reversed) and (not hit_tp2_now):
                            exit_px = stop_price if hit_trail_sl else (max(c_bar, stop_price) if trade_dir == 1 else min(c_bar, stop_price))
                            total_run_pts = max((exit_px - entry_price) if trade_dir == 1 else (entry_price - exit_px), locked_tp2_pts * 0.85)
                            bonus_cr = max(0.0, total_run_pts - locked_tp1_pts) * 0.6
                            gross_profit += bonus_cr
                            eff_pts = round(locked_tp1_pts + bonus_cr, 1)
                            cur_tr["live_pts"] = round(total_run_pts, 1)
                            cur_tr["weighted_pts"] = round(eff_pts * cur_tr["lot_mult"], 1)
                            cur_tr["close_time"] = b_ist_full
                            cur_tr["status"] = "🚀 TRAIL EXIT @ $" + format(exit_px, ",.1f") + " (" + b_ist_short + ")"
                            cur_tr["exit_reason"] = "🚀 TP2 ट्रेलिंग प्रॉफिट बुक: +" + format(total_run_pts, ".1f") + "p"
                            _update_deficit(eff_pts, cur_tr["lot_mult"])
                            trade_dir = 0

                    if trade_dir != 0 and (not tp2_reached):
                        wick_hit_sl = (l_bar <= stop_price) if trade_dir == 1 else (h_bar >= stop_price)
                        close_hit_sl = (c_bar <= stop_price) if trade_dir == 1 else (c_bar >= stop_price)
                        brick_bad = (brick_dir == -1 and c_bar < brick_bot) if trade_dir == 1 else (brick_dir == 1 and c_bar > brick_top)
                        st_bad = (st_trend == -1) if trade_dir == 1 else (st_trend == 1)
                        hard_crash = (l_bar <= hard_stop_price) if trade_dir == 1 else (h_bar >= hard_stop_price)
                        sl_trig = (close_hit_sl or brick_bad or st_bad or hard_crash) if anti_wick_sl else (wick_hit_sl or st_bad)

                        if sl_trig and (not hit_tp1_now):
                            if not tp1_reached:
                                total_losses += 1
                                actual_loss = min(abs(entry_price - c_bar), locked_sl_pts * 1.15) if (anti_wick_sl and not hard_crash) else locked_sl_pts
                                gross_loss += actual_loss
                                total_brok += brok_pts
                                cur_tr["live_pts"] = round(-actual_loss, 1)
                                cur_tr["weighted_pts"] = round(-actual_loss * cur_tr["lot_mult"], 1)
                                cur_tr["close_time"] = b_ist_full
                                cur_tr["status"] = "❌ SL HIT @ $" + format(c_bar, ",.1f") + " (" + b_ist_short + ")"
                                cur_tr["exit_reason"] = "❌ स्मार्ट शील्ड SL हिट: -" + format(actual_loss, ".1f") + "p"
                                _update_deficit(-actual_loss, cur_tr["lot_mult"])
                            else:
                                cur_tr["live_pts"] = round(locked_tp1_pts, 1)
                                cur_tr["weighted_pts"] = round(locked_tp1_pts * cur_tr["lot_mult"], 1)
                                cur_tr["close_time"] = b_ist_full
                                cur_tr["status"] = "✅ TP1 BOOKED / BE EXIT (" + b_ist_short + ")"
                                cur_tr["exit_reason"] = "✅ TP1 (+" + format(locked_tp1_pts, ".1f") + "p) पहले ही बुक — शेष सुरक्षित बंद।"
                                _update_deficit(locked_tp1_pts, cur_tr["lot_mult"])
                            trade_dir = 0

                can_open = (trade_dir == 0) or (tp1_reached and (trig_flip_buy or trig_flip_sell))
                if can_open and (trig_flip_buy or trig_step_buy or trig_flip_sell or trig_step_sell):
                    if trade_dir != 0 and trade_records and "ACTIVE" in trade_records[-1]["status"]:
                        prev_tr = trade_records[-1]
                        prev_tr["live_pts"] = round(locked_tp1_pts, 1)
                        prev_tr["weighted_pts"] = round(locked_tp1_pts * prev_tr["lot_mult"], 1)
                        prev_tr["close_time"] = b_ist_full
                        prev_tr["status"] = "✅ TP1 BOOKED + REVERSE (" + b_ist_short + ")"
                        _update_deficit(locked_tp1_pts, prev_tr["lot_mult"])

                    is_long = trig_flip_buy or trig_step_buy
                    algo_buy_trig = is_long
                    algo_sell_trig = not is_long
                    sig_dir = "BUY" if is_long else "SELL"
                    s_kind = "CORE SIGNAL" if (trig_flip_buy or trig_flip_sell) else ("MOMENTUM #" + str(brick_streak))

                    if is_long:
                        pending_flip_buy = False
                    else:
                        pending_flip_sell = False

                    trade_dir = 1 if is_long else -1
                    entry_bar = i
                    entry_price = c_bar
                    max_fav_price = c_bar
                    tp1_reached = False
                    tp2_reached = False

                    locked_tp1_pts = box_size * tp1_bricks
                    locked_tp2_pts = box_size * tp2_bricks
                    locked_sl_pts = box_size * sl_bricks

                    tp1_price = (entry_price + locked_tp1_pts) if is_long else (entry_price - locked_tp1_pts)
                    tp2_price = (entry_price + locked_tp2_pts) if is_long else (entry_price - locked_tp2_pts)
                    stop_price = (entry_price - locked_sl_pts) if is_long else (entry_price + locked_sl_pts)
                    hard_stop_price = (stop_price - box_size * 0.5) if is_long else (stop_price + box_size * 0.5)

                    l_mult, l_rsn = quant_lot_sizer(sig_dir, sim_loss_streak, sim_deficit_pts, er, box_size, max_lot_mult)
                    last_sig_bar_ts = t_ms
                    last_sig_dir = sig_dir
                    last_sig_price = c_bar
                    last_sig_time_str = b_ist_full
                    last_sig_kind = s_kind

                    trade_records.append({
                        "open_ts": t_ms / 1000.0,
                        "bar_ts": t_ms,
                        "open_time": b_ist_full,
                        "close_time": "",
                        "type": sig_dir,
                        "sig_kind": s_kind,
                        "entry": round(entry_price, 1),
                        "tp1": round(tp1_price, 1),
                        "tp2": round(tp2_price, 1),
                        "sl": round(stop_price, 1),
                        "hard_sl": round(hard_stop_price, 1),
                        "locked_tp1_pts": round(locked_tp1_pts, 1),
                        "locked_tp2_pts": round(locked_tp2_pts, 1),
                        "locked_sl_pts": round(locked_sl_pts, 1),
                        "tp1_hit": False,
                        "tp2_hit": False,
                        "box_at_entry": round(box_size, 1),
                        "lot_mult": l_mult,
                        "lot_size": base_lot_int * l_mult,
                        "lot_reason": l_rsn,
                        "live_pts": 0.0, "weighted_pts": 0.0, "peak_pts": 0.0,
                        "status": "ACTIVE (TP/SL + TRAIL)",
                        "entry_reason": "🔥 " + s_kind + " " + sig_dir + " (Unit: $" + format(box_size, ".0f") + " | Idx: " + format(er, ".2f") + ")",
                        "exit_reason": "चालू है — TP1: $" + format(tp1_price, ",.1f") + " | TP2: $" + format(tp2_price, ",.1f") + " | SL: $" + format(stop_price, ",.1f")
                    })

            if i >= n - 220 or algo_buy_trig or algo_sell_trig:
                chart_points.append({
                    "time": b_ist_short,
                    "close": round(c_bar, 1),
                    "rclose": round(r_close, 1),
                    "kama": round(kama, 1),
                    "kama_up": kama >= prev_kama,
                    "er_ok": er_ok,
                    "st": round(st_line, 1),
                    "ma": round(ma_val, 1),
                    "trend": st_trend,
                    "bdir": brick_dir,
                    "sig": "BUY" if algo_buy_trig else ("SELL" if algo_sell_trig else None)
                })

            last_box_size = box_size
            last_rclose = r_close
            last_st_line = st_line
            last_kama = kama
            last_er = er
            last_er_ok = er_ok
            last_kama_bull = kama_bull
            last_kama_bear = kama_bear
            last_ma_val = ma_val
            last_ma_bull = ma_bull_ok
            last_ma_bear = ma_bear_ok

        tot_trades = total_wins + total_losses
        win_rate = (float(total_wins) / float(tot_trades) * 100.0) if tot_trades > 0 else 0.0
        net_profit = gross_profit - gross_loss - total_brok

        return {
            "timeframe": tf,
            "bars_loaded": n,
            "box_size": round(last_box_size, 1),
            "macro_atr": round(cur_macro_atr, 1) if cur_macro_atr is not None else 0.0,
            "brick_top": round(brick_top, 1),
            "brick_bot": round(brick_bot, 1),
            "brick_dir": brick_dir,
            "brick_streak": brick_streak,
            "r_close": round(last_rclose, 1),
            "st_trend": st_trend,
            "st_line": round(last_st_line, 1),
            "kama": round(last_kama, 1),
            "er": round(last_er, 2),
            "er_ok": last_er_ok,
            "kama_bull": last_kama_bull,
            "kama_bear": last_kama_bear,
            "ma_val": round(last_ma_val, 1),
            "ma_bull": last_ma_bull,
            "ma_bear": last_ma_bear,
            "last_confirmed_close": round(closes[-1], 1),
            "last_sig_bar_ts": last_sig_bar_ts,
            "last_sig_dir": last_sig_dir,
            "last_sig_price": round(last_sig_price, 1),
            "last_sig_time_str": last_sig_time_str,
            "last_sig_kind": last_sig_kind,
            "bt": {
                "tot_trades": tot_trades,
                "wins": total_wins,
                "losses": total_losses,
                "win_rate": round(win_rate, 1),
                "tp2_hits": tp2_runner_hits,
                "blocked": blocked_signals,
                "gross_profit": round(gross_profit, 1),
                "gross_loss": round(gross_loss, 1),
                "total_brok": round(total_brok, 1),
                "net_profit": round(net_profit, 1)
            },
            "sim_loss_streak": sim_loss_streak,
            "sim_deficit_pts": sim_deficit_pts,
            "trade_records": list(reversed(trade_records[-40:])),
            "chart_points": chart_points[-170:]
        }
    except Exception as e:
        return {"error": str(e)}

# ============================================================================
# PURE SVG LIVE CHART (STEALTH LABELS — INCLUDES MACRO LINE SAFELY)
# ============================================================================
def build_quant_svg_chart(rk: dict, live_px: float, active_tr: dict, use_tpsl: bool, use_macro_ma: bool) -> str:
    pts = rk.get("chart_points", [])
    if len(pts) < 5:
        return "<div style='text-align:center; color:#64748b; padding:50px;'>📊 लाइव चार्ट डेटा तैयार हो रहा है...</div>"

    w, h = 920, 345
    pad_l, pad_r, pad_t, pad_b = 14, 92, 22, 28
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b

    all_y = [live_px, rk.get("st_line", live_px), rk.get("kama", live_px)]
    for p in pts:
        all_y.extend([p["close"], p["st"], p["kama"], p["rclose"]])
    if active_tr:
        for k in ["entry", "tp1", "tp2", "sl"]:
            v = float(active_tr.get(k, 0.0) or 0.0)
            if v > 0:
                all_y.append(v)

    base_min, base_max = min(all_y), max(all_y)
    base_span = max(50.0, base_max - base_min)

    ma_vals = [p["ma"] for p in pts if "ma" in p]
    show_ma_on_chart = False
    if use_macro_ma and ma_vals:
        ma_last = ma_vals[-1]
        if (base_min - base_span * 0.65) <= ma_last <= (base_max + base_span * 0.65):
            show_ma_on_chart = True
            for mv in ma_vals:
                if (base_min - base_span * 0.65) <= mv <= (base_max + base_span * 0.65):
                    all_y.append(mv)

    min_y, max_y = min(all_y), max(all_y)
    span_y = max(50.0, max_y - min_y)
    min_y -= span_y * 0.07
    max_y += span_y * 0.07
    span_y = max_y - min_y

    def to_x(idx, total):
        return pad_l + (idx / max(1, total - 1)) * plot_w

    def to_y(val):
        clamped = max(min_y, min(max_y, val))
        return pad_t + plot_h - ((clamped - min_y) / span_y) * plot_h

    n = len(pts)
    grid_parts = []
    for i in range(5):
        gy = pad_t + (i / 4.0) * plot_h
        gval = max_y - (i / 4.0) * span_y
        grid_parts.append(f"<line x1='{pad_l}' y1='{gy:.1f}' x2='{w - pad_r}' y2='{gy:.1f}' stroke='#1e293b' stroke-dasharray='3,3' stroke-width='1'/>")
        grid_parts.append(f"<text x='{w - pad_r + 6}' y='{gy + 4:.1f}' fill='#94a3b8' font-size='11' font-family='monospace'>${gval:,.0f}</text>")

    for idx_pos in [0, n // 3, (2 * n) // 3, n - 1]:
        if 0 <= idx_pos < n:
            tx = to_x(idx_pos, n)
            t_lbl = pts[idx_pos]["time"]
            grid_parts.append(f"<text x='{tx:.1f}' y='{h - 6}' fill='#64748b' font-size='10.5' text-anchor='middle'>{t_lbl}</text>")

    price_coords = []
    ma_coords = []
    flow_parts = []
    step_parts = []
    base_parts = []
    marker_parts = []

    for i, p in enumerate(pts):
        x1 = to_x(i, n)
        yc = to_y(p["close"])
        yst = to_y(p["st"])
        yk = to_y(p["kama"])
        yr = to_y(p["rclose"])
        price_coords.append(f"{x1:.1f},{yc:.1f}")

        if show_ma_on_chart and "ma" in p:
            yma = to_y(p["ma"])
            ma_coords.append(f"{x1:.1f},{yma:.1f}")

        if i > 0:
            x0 = to_x(i - 1, n)
            yst0 = to_y(pts[i - 1]["st"])
            yk0 = to_y(pts[i - 1]["kama"])
            yr0 = to_y(pts[i - 1]["rclose"])

            base_col = "#00c891" if p["trend"] == 1 else "#f03769"
            if p["trend"] == pts[i - 1]["trend"]:
                base_parts.append(f"<path d='M {x0:.1f} {yst0:.1f} L {x1:.1f} {yst0:.1f} L {x1:.1f} {yst:.1f}' stroke='{base_col}' stroke-width='2.6' fill='none'/>")

            st_col = "#00c891" if p["bdir"] == 1 else "#f03769"
            step_parts.append(f"<path d='M {x0:.1f} {yr0:.1f} L {x1:.1f} {yr0:.1f} L {x1:.1f} {yr:.1f}' stroke='{st_col}' stroke-width='1.1' opacity='0.5' fill='none'/>")

            fl_col = "#f97316" if not p["er_ok"] else ("#22d3ee" if p["kama_up"] else "#facc15")
            flow_parts.append(f"<line x1='{x0:.1f}' y1='{yk0:.1f}' x2='{x1:.1f}' y2='{yk:.1f}' stroke='{fl_col}' stroke-width='1.8'/>")

        if p.get("sig") == "BUY":
            marker_parts.append(f"<polygon points='{x1:.1f},{yst - 2:.1f} {x1 - 6:.1f},{yst + 11:.1f} {x1 + 6:.1f},{yst + 11:.1f}' fill='#00c891' stroke='#052e16' stroke-width='1'/>")
            marker_parts.append(f"<text x='{x1:.1f}' y='{yst + 22:.1f}' fill='#4ade80' font-size='10' font-weight='bold' text-anchor='middle'>BUY</text>")
        elif p.get("sig") == "SELL":
            marker_parts.append(f"<polygon points='{x1:.1f},{yst + 2:.1f} {x1 - 6:.1f},{yst - 11:.1f} {x1 + 6:.1f},{yst - 11:.1f}' fill='#f03769' stroke='#450a0a' stroke-width='1'/>")
            marker_parts.append(f"<text x='{x1:.1f}' y='{yst - 14:.1f}' fill='#f87171' font-size='10' font-weight='bold' text-anchor='middle'>SELL</text>")

    lvl_parts = []
    if active_tr:
        ent_v = float(active_tr.get("entry", 0.0) or 0.0)
        if ent_v > 0:
            ye = to_y(ent_v)
            lvl_parts.append(f"<line x1='{pad_l}' y1='{ye:.1f}' x2='{w - pad_r}' y2='{ye:.1f}' stroke='#60a5fa' stroke-dasharray='4,3' stroke-width='1.3'/>")
        if use_tpsl:
            tp1_v = float(active_tr.get("tp1", 0.0) or 0.0)
            tp2_v = float(active_tr.get("tp2", 0.0) or 0.0)
            sl_v = float(active_tr.get("sl", 0.0) or 0.0)
            if tp1_v > 0:
                y1 = to_y(tp1_v)
                lvl_parts.append(f"<line x1='{pad_l}' y1='{y1:.1f}' x2='{w - pad_r}' y2='{y1:.1f}' stroke='#84cc16' stroke-width='1.2' opacity='0.8'/>")
            if tp2_v > 0:
                y2 = to_y(tp2_v)
                lvl_parts.append(f"<line x1='{pad_l}' y1='{y2:.1f}' x2='{w - pad_r}' y2='{y2:.1f}' stroke='#22c55e' stroke-dasharray='3,3' stroke-width='1.6'/>")
            if sl_v > 0:
                ys = to_y(sl_v)
                sl_c = "#facc15" if active_tr.get("tp1_hit") else "#ef4444"
                lvl_parts.append(f"<line x1='{pad_l}' y1='{ys:.1f}' x2='{w - pad_r}' y2='{ys:.1f}' stroke='{sl_c}' stroke-dasharray='6,3' stroke-width='1.8'/>")
                lvl_parts.append(f"<rect x='{w - pad_r + 2}' y='{ys - 8:.1f}' width='86' height='17' rx='3' fill='{sl_c}'/>")
                lvl_parts.append(f"<text x='{w - pad_r + 45}' y='{ys + 3.5:.1f}' fill='#090d16' font-size='10' font-weight='bold' text-anchor='middle'>SL ${sl_v:,.0f}</text>")

    ma_poly = ""
    ma_tag = ""
    if show_ma_on_chart and ma_coords:
        ma_coords_str = " ".join(ma_coords)
        ma_poly = f"<polyline points='{ma_coords_str}' fill='none' stroke='#c084fc' stroke-dasharray='5,3' stroke-width='2.0' opacity='0.9'/>"
        ma_val_now = rk.get("ma_val", live_px)
        y_ma_now = to_y(ma_val_now)
        ma_tag = (
            f"<rect x='{w - pad_r + 2}' y='{y_ma_now - 8:.1f}' width='86' height='17' rx='3' fill='#c084fc'/>"
            f"<text x='{w - pad_r + 45}' y='{y_ma_now + 3.5:.1f}' fill='#090d16' font-size='9.5' font-weight='bold' text-anchor='middle'>Macro ${ma_val_now:,.0f}</text>"
        )

    coords_str = " ".join(price_coords)
    price_poly = f"<polyline points='{coords_str}' fill='none' stroke='#e2e8f0' stroke-width='1.4' opacity='0.85'/>"
    y_live = to_y(live_px)
    base_val_now = rk.get("st_line", live_px)
    y_base_now = to_y(base_val_now)
    base_now_col = "#00c891" if rk.get("st_trend", 1) == 1 else "#f03769"
    last_x = to_x(n - 1, n)

    live_tags = (
        ma_tag
        + f"<circle cx='{last_x:.1f}' cy='{y_live:.1f}' r='3.5' fill='#38bdf8'/>"
        + f"<rect x='{w - pad_r + 2}' y='{y_base_now - 8:.1f}' width='86' height='17' rx='3' fill='{base_now_col}'/>"
        + f"<text x='{w - pad_r + 45}' y='{y_base_now + 3.5:.1f}' fill='#090d16' font-size='10' font-weight='bold' text-anchor='middle'>Base ${base_val_now:,.0f}</text>"
        + f"<rect x='{w - pad_r + 2}' y='{y_live - 8:.1f}' width='86' height='17' rx='3' fill='#38bdf8'/>"
        + f"<text x='{w - pad_r + 45}' y='{y_live + 3.5:.1f}' fill='#090d16' font-size='10' font-weight='bold' text-anchor='middle'>Px ${live_px:,.0f}</text>"
    )

    svg_inner = (
        "".join(grid_parts)
        + "".join(step_parts)
        + ma_poly
        + "".join(flow_parts)
        + "".join(base_parts)
        + "".join(lvl_parts)
        + price_poly
        + "".join(marker_parts)
        + live_tags
    )
    return f"<svg viewBox='0 0 {w} {h}' style='width:100%; height:auto; background:#090d16; border-radius:8px; display:block;'>{svg_inner}</svg>"

# ============================================================================
# 24x7 BACKGROUND WORKER
# ============================================================================
def _cfg_signature(cfg: dict) -> str:
    return json.dumps(cfg, sort_keys=True)

def background_worker(eng, worker_id):
    last_cfg_sig = ""

    def _init_meta():
        eng["server_ip"] = fetch_server_public_ip()
        auto_verify_delta_demo_wallet(eng)
        models = fetch_available_api_models(eng.get("api_key", ""))
        eng["available_models"] = models
        if models:
            eng["active_ai_model"] = "🟢 " + models[0] + " (Auto)"
        eng["models_fetched"] = True

    threading.Thread(target=_init_meta, daemon=True).start()

    while True:
        if eng.get("worker_id") != worker_id:
            break
        try:
            now_ts = time.time()
            ist_str = get_ist_time_str()
            px_res = fetch_live_btc_price()

            if isinstance(px_res, float) and px_res > 0:
                px = px_res
                eng["px"] = px
                eng["last_update"] = ist_str

                act_tr = eng.get("active_trade")
                if act_tr is not None:
                    t_mult = int(act_tr.get("lot_mult", 1))
                    move = (px - act_tr["entry"]) if act_tr["type"] == "BUY" else (act_tr["entry"] - px)
                    act_tr["live_pts"] = round(move, 1)
                    act_tr["weighted_pts"] = round(move * t_mult, 1)
                    act_tr["peak_pts"] = round(max(act_tr["peak_pts"], move), 1)

            cfg_snap = dict(eng["cfg"])
            cur_sig = _cfg_signature(cfg_snap)
            cfg_changed = (cur_sig != last_cfg_sig)
            poll_interval = 6 if cfg_snap["timeframe"] == "1m" else 10

            if cfg_changed or (now_ts - eng["last_kline_ts"] >= poll_interval):
                rk_data = fetch_renko_kama_engine(cfg_snap)
                if rk_data and "error" not in rk_data:
                    eng["last_err"] = None
                    if eng["px"] <= 0:
                        eng["px"] = rk_data.get("last_confirmed_close", 0.0)
                        eng["last_update"] = ist_str

                    prev_sig_ts = eng.get("last_handled_sig_ts", 0)
                    prev_active = eng.get("active_trade")
                    eng["renko"] = rk_data
                    eng["signal_history"] = rk_data.get("trade_records", [])
                    eng["loss_streak"] = rk_data.get("sim_loss_streak", 0)
                    eng["deficit_pts"] = rk_data.get("sim_deficit_pts", 0.0)

                    latest_tr = eng["signal_history"][0] if eng["signal_history"] else None
                    new_active = latest_tr if (latest_tr and "ACTIVE" in latest_tr["status"]) else None

                    if cfg_changed or prev_sig_ts == 0:
                        eng["last_handled_sig_ts"] = rk_data.get("last_sig_bar_ts", 0)
                        eng["active_trade"] = new_active
                        if new_active:
                            eng["current_lot_mult"] = new_active.get("lot_mult", 1)
                            eng["current_lot_size"] = new_active.get("lot_size", cfg_snap["base_lot"])
                            eng["last_lot_reason"] = new_active.get("lot_reason", "")
                    else:
                        new_sig_ts = rk_data.get("last_sig_bar_ts", 0)
                        if new_sig_ts > prev_sig_ts and new_active is not None:
                            eng["last_handled_sig_ts"] = new_sig_ts
                            l_mult, l_rsn = decide_lot_multiplier_with_ai(eng, new_active["type"], eng["loss_streak"], eng["deficit_pts"])
                            final_lots = max(1, int(cfg_snap["base_lot"])) * l_mult
                            new_active["lot_mult"] = l_mult
                            new_active["lot_size"] = final_lots
                            new_active["lot_reason"] = l_rsn
                            eng["current_lot_mult"] = l_mult
                            eng["current_lot_size"] = final_lots
                            eng["last_lot_reason"] = l_rsn

                            had_prev = prev_active is not None
                            prev_lots = int(prev_active.get("lot_size", 1)) if had_prev else 0
                            eng["active_trade"] = new_active
                            eng["sound_event"] = {"id": now_ts, "type": "BULL" if new_active["type"] == "BUY" else "BEAR"}

                            execute_delta_entry_and_exit(
                                eng,
                                action_kind="FLIP" if had_prev else "OPEN",
                                direction=new_active["type"],
                                target_lot=final_lots,
                                close_prev_lot=prev_lots,
                                note=new_active["sig_kind"] + " " + new_active["type"]
                            )
                        elif prev_active is not None and new_active is None:
                            eng["active_trade"] = None
                            eng["sound_event"] = {"id": now_ts, "type": "EXIT"}
                            execute_delta_entry_and_exit(
                                eng,
                                action_kind="CLOSE_ONLY",
                                direction=prev_active["type"],
                                target_lot=0,
                                close_prev_lot=int(prev_active.get("lot_size", 1)),
                                note="Confirmed Exit"
                            )
                        else:
                            if prev_active is not None and new_active is not None and prev_active.get("bar_ts") == new_active.get("bar_ts"):
                                new_active["lot_mult"] = prev_active.get("lot_mult", new_active["lot_mult"])
                                new_active["lot_size"] = prev_active.get("lot_size", new_active["lot_size"])
                                new_active["lot_reason"] = prev_active.get("lot_reason", new_active["lot_reason"])
                                if new_active.get("tp1_hit") and not prev_active.get("tp1_hit"):
                                    eng["sound_event"] = {"id": now_ts, "type": "TRAIL"}
                            eng["active_trade"] = new_active

                    last_cfg_sig = cur_sig
                elif rk_data and "error" in rk_data:
                    eng["last_err"] = rk_data["error"]
                eng["last_kline_ts"] = now_ts

        except Exception as e:
            eng["last_err"] = str(e)
        time.sleep(1.5)

@st.cache_resource
def get_master_engine_v28_4():
    wid = int(time.time() * 1000)
    eng = {
        "worker_id": wid, "px": 0.0, "last_update": "--:--:--",
        "server_ip": "Detecting...",
        "delta_base_url": "https://cdn-ind.testnet.deltaex.org",
        "delta_api_key": HARDCODED_DELTA_API_KEY,
        "delta_api_secret": HARDCODED_DELTA_API_SECRET,
        "delta_enabled": True,
        "delta_product_id": None,
        "delta_last_status": "⏳ Delta Demo Connecting...",
        "cfg": {
            "timeframe": "5m",
            "sig_mode": MODE_LABELS[0],
            "use_streak_filter": True,
            "max_brick_streak": 4,
            "use_auto_box": True,
            "atr_period": 5,
            "range_divisor": 10.0,
            "manual_box": 150.0,
            "st_factor": 3.0,
            "use_gaussian": True,
            "gauss_period": 20,
            "kama_src_type": SRC_LABELS[0],
            "kama_len": 27,
            "use_kama_er": False,
            "min_kama_er": 0.20,
            "use_macro_ma": True,
            "macro_ma_len": 200,
            "macro_ma_type": MACRO_TYPE_LABELS[0],
            "macro_ma_src": SRC_LABELS[1],
            "use_tpsl_engine": True,
            "tp1_bricks": 0.5,
            "tp2_bricks": 2.2,
            "sl_bricks": 1.4,
            "use_trail_beyond_tp2": True,
            "trail_lock_bricks": 0.8,
            "anti_wick_sl": True,
            "brok_pts": 10.0,
            "base_lot": 1,
            "max_lot_mult": 3
        },
        "current_lot_mult": 1,
        "current_lot_size": 1,
        "loss_streak": 0,
        "deficit_pts": 0.0,
        "last_lot_reason": "✅ क्वांट अल्गो इंजन सक्रिय।",
        "signal_history": [], "active_trade": None,
        "last_kline_ts": 0.0, "last_handled_sig_ts": 0,
        "renko": {},
        "available_models": [], "models_fetched": False,
        "active_ai_model": "🟢 Auto-AI Ready",
        "sound_event": {"id": 0.0, "type": "BULL"},
        "api_key": "", "last_err": None
    }
    threading.Thread(target=background_worker, args=(eng, wid), daemon=True).start()
    return eng

eng = get_master_engine_v28_4()

try:
    if "GEMINI_API_KEY" in st.secrets:
        eng["api_key"] = str(st.secrets["GEMINI_API_KEY"]).strip()
except Exception:
    pass

if "last_played_sound_id" not in st.session_state:
    st.session_state["last_played_sound_id"] = 0.0

# ============================================================================
# COLLAPSED SIDEBAR (100% STEALTH LABELS + MACRO FILTER SOURCE SELECTOR)
# ============================================================================
with st.sidebar:
    st.markdown("### ⚙️ सिस्टम पैरामीटर्स")
    st.caption("स्टेप 1: डायनामिक रेंज और बेस सेटिंग्स")
    eng["cfg"]["use_auto_box"] = st.checkbox("ऑटो रेंज स्केल चालू रखें", value=bool(eng["cfg"]["use_auto_box"]))
    eng["cfg"]["atr_period"] = int(st.number_input("मैक्रो रेंज पीरियड", min_value=1, max_value=30, value=int(eng["cfg"]["atr_period"])))
    eng["cfg"]["range_divisor"] = float(st.number_input("रेंज डिवाइजर (10=बड़ा, 15=मीडियम, 20=छोटा)", min_value=1.0, max_value=60.0, value=float(eng["cfg"]["range_divisor"]), step=1.0))
    eng["cfg"]["manual_box"] = float(st.number_input("मैनुअल यूनिट साइज (ऑटो बंद होने पर)", min_value=10.0, max_value=2000.0, value=float(eng["cfg"]["manual_box"]), step=10.0))
    eng["cfg"]["st_factor"] = float(st.number_input("बेस मल्टीप्लायर", min_value=1.0, max_value=8.0, value=float(eng["cfg"]["st_factor"]), step=0.5))
    eng["cfg"]["use_gaussian"] = st.checkbox("प्राइस स्मूदिंग चालू रखें", value=bool(eng["cfg"]["use_gaussian"]))
    eng["cfg"]["gauss_period"] = int(st.number_input("स्मूदिंग पीरियड", min_value=2, max_value=100, value=int(eng["cfg"]["gauss_period"])))

    st.markdown("---")
    st.caption("स्टेप 2: अडेप्टिव एवं मैक्रो ट्रेंड फ़िल्टर")
    eng["cfg"]["use_macro_ma"] = st.checkbox("🛡️ मैक्रो ट्रेंड फ़िल्टर (ऊपर=BUY, नीचे=SELL)", value=bool(eng["cfg"]["use_macro_ma"]))
    eng["cfg"]["macro_ma_len"] = int(st.number_input("मैक्रो फ़िल्टर पीरियड", min_value=10, max_value=500, value=int(eng["cfg"]["macro_ma_len"]), step=10))
    m_type_idx = 0 if eng["cfg"]["macro_ma_type"] == MACRO_TYPE_LABELS[0] else 1
    eng["cfg"]["macro_ma_type"] = st.selectbox("मैक्रो फ़िल्टर टाइप", MACRO_TYPE_LABELS, index=m_type_idx)
    m_src_idx = 0 if eng["cfg"].get("macro_ma_src", SRC_LABELS[1]) == SRC_LABELS[0] else 1
    eng["cfg"]["macro_ma_src"] = st.selectbox("मैक्रो फ़िल्टर सोर्स", SRC_LABELS, index=m_src_idx)
    k_idx = 0 if eng["cfg"]["kama_src_type"] == SRC_LABELS[0] else 1
    eng["cfg"]["kama_src_type"] = st.selectbox("फ़िल्टर सोर्स", SRC_LABELS, index=k_idx)
    eng["cfg"]["kama_len"] = int(st.number_input("फ़िल्टर पीरियड", min_value=5, max_value=100, value=int(eng["cfg"]["kama_len"])))
    eng["cfg"]["use_kama_er"] = st.checkbox("साइडवेज़ स्ट्रेंथ फ़िल्टर", value=bool(eng["cfg"]["use_kama_er"]))
    eng["cfg"]["min_kama_er"] = float(st.number_input("न्यूनतम स्ट्रेंथ इंडेक्स", min_value=0.05, max_value=0.60, value=float(eng["cfg"]["min_kama_er"]), step=0.05))
    eng["cfg"]["use_streak_filter"] = st.checkbox("मैक्स सीक्वेंस फ़िल्टर", value=bool(eng["cfg"]["use_streak_filter"]))
    eng["cfg"]["max_brick_streak"] = int(st.number_input("अधिकतम लगातार स्टेप्स", min_value=2, max_value=12, value=int(eng["cfg"]["max_brick_streak"])))

    st.markdown("---")
    st.caption("स्टेप 3: TP / SL / ट्रेलिंग / फीस")
    eng["cfg"]["tp1_bricks"] = float(st.number_input("TP1 टारगेट (यूनिट)", min_value=0.4, max_value=5.0, value=float(eng["cfg"]["tp1_bricks"]), step=0.05))
    eng["cfg"]["tp2_bricks"] = float(st.number_input("TP2 रनर टारगेट (यूनिट)", min_value=1.0, max_value=10.0, value=float(eng["cfg"]["tp2_bricks"]), step=0.1))
    eng["cfg"]["sl_bricks"] = float(st.number_input("Stop Loss दूरी (यूनिट)", min_value=0.5, max_value=5.0, value=float(eng["cfg"]["sl_bricks"]), step=0.1))
    eng["cfg"]["use_trail_beyond_tp2"] = st.checkbox("TP2 के बाद प्रॉफिट ट्रेलिंग", value=bool(eng["cfg"]["use_trail_beyond_tp2"]))
    eng["cfg"]["trail_lock_bricks"] = float(st.number_input("TP2 ट्रेलिंग गैप (यूनिट)", min_value=0.3, max_value=3.0, value=float(eng["cfg"]["trail_lock_bricks"]), step=0.1))
    eng["cfg"]["anti_wick_sl"] = st.checkbox("स्मार्ट Anti-Wick SL", value=bool(eng["cfg"]["anti_wick_sl"]))
    eng["cfg"]["brok_pts"] = float(st.number_input("ब्रोकरेज/फीस प्रति ट्रेड (Pts)", min_value=0.0, max_value=100.0, value=float(eng["cfg"]["brok_pts"]), step=1.0))

    st.markdown("---")
    st.caption("स्टेप 4: Delta Demo लॉट और AI रिकवरी")
    eng["delta_enabled"] = st.checkbox("⚡ Delta Demo ऑटो ऑर्डर चालू", value=bool(eng.get("delta_enabled", True)))
    eng["cfg"]["base_lot"] = int(st.number_input("Base Lot Size", min_value=1, max_value=20, value=int(eng["cfg"]["base_lot"])))
    eng["cfg"]["max_lot_mult"] = int(st.number_input("AI Max Recovery Multiplier (1 = Fixed)", min_value=1, max_value=5, value=int(eng["cfg"]["max_lot_mult"])))

# ============================================================================
# TOP CONTROL BAR (MOBILE-CLEAN, RESPONSIVE)
# ============================================================================
c_tf, c_mode, c_tpsl, c_ref, c_snd = st.columns([0.18, 0.28, 0.22, 0.18, 0.14])

with c_tf:
    cur_tf = eng["cfg"].get("timeframe", "5m")
    cur_tf_idx = TF_OPTIONS.index(cur_tf) if cur_tf in TF_OPTIONS else 2
    sel_tf = st.selectbox("⏱️ टाइमफ्रेम (TF)", TF_OPTIONS, index=cur_tf_idx)
    if sel_tf != cur_tf:
        eng["cfg"]["timeframe"] = sel_tf
        eng["last_kline_ts"] = 0.0

with c_mode:
    cur_m = eng["cfg"].get("sig_mode", MODE_LABELS[0])
    m_idx = 0 if cur_m == MODE_LABELS[0] else 1
    sel_mode = st.selectbox("📌 सिग्नल मोड", MODE_LABELS, index=m_idx)
    if sel_mode != cur_m:
        eng["cfg"]["sig_mode"] = sel_mode
        eng["last_kline_ts"] = 0.0

with c_tpsl:
    st.markdown("<div class='desk-spacer'></div>", unsafe_allow_html=True)
    sel_tpsl = st.checkbox("🎯 TP/SL + Trail (बंद = Flip)", value=bool(eng["cfg"]["use_tpsl_engine"]))
    if sel_tpsl != eng["cfg"]["use_tpsl_engine"]:
        eng["cfg"]["use_tpsl_engine"] = sel_tpsl
        eng["last_kline_ts"] = 0.0

with c_ref:
    st.markdown("<div class='desk-spacer'></div>", unsafe_allow_html=True)
    if st.button("🔄 रिफ्रेश / IP"):
        eng["last_kline_ts"] = 0.0
        threading.Thread(target=lambda: (eng.__setitem__("server_ip", fetch_server_public_ip()), auto_verify_delta_demo_wallet(eng)), daemon=True).start()

with c_snd:
    st.markdown("<div class='desk-spacer'></div>", unsafe_allow_html=True)
    sound_enabled = st.checkbox("🔊 साउंड", value=True)

# ============================================================================
# LIVE DASHBOARD RENDERER (MOBILE RESPONSIVE + 100% STEALTH UI)
# ============================================================================
def render_live_dashboard():
    srv_ip_txt = str(eng.get("server_ip", "Detecting..."))
    ai_mod_txt = str(eng.get("active_ai_model", "Auto"))
    delta_st_txt = str(eng.get("delta_last_status", "Ready"))

    st.markdown(clean_html(
        "<div class='status-strip'>"
        "<div class='ip-badge-box'><span>🌐 <b>Server IP:</b></span>"
        "<code style='color:#facc15; background:#1e293b; padding:2px 8px; border-radius:5px; font-size:12.5px; font-weight:900;'>" + srv_ip_txt + "</code></div>"
        "<div class='ai-badge-box'><span>🧠 <b>AI Engine:</b></span>"
        "<b style='color:#4ade80; font-size:12.5px;'>" + ai_mod_txt + "</b></div>"
        "<div class='delta-badge-box'><span>⚡ <b>Delta Demo:</b></span>"
        "<span style='color:#38bdf8; font-weight:700; font-size:12px;'>" + delta_st_txt + "</span></div>"
        "</div>"
    ), unsafe_allow_html=True)

    curr_snd = eng.get("sound_event", {"id": 0.0, "type": "BULL"})
    if sound_enabled and curr_snd["id"] > 0 and curr_snd["id"] != st.session_state["last_played_sound_id"]:
        st.session_state["last_played_sound_id"] = curr_snd["id"]
        b64 = create_sound_b64(curr_snd["type"])
        components.html('<audio autoplay="true"><source src="data:audio/wav;base64,' + b64 + '" type="audio/wav"></audio>', height=0, width=0)

    rk = eng.get("renko", {})
    if eng["px"] > 0 and rk.get("st_line", 0.0) > 0:
        cfg = eng["cfg"]
        act_tr = eng.get("active_trade")
        bt = rk.get("bt", {})
        st_line_px = rk.get("st_line", eng["px"])
        box_sz = rk.get("box_size", 150.0)
        st_dist_pts = abs(eng["px"] - st_line_px)
        tf_lbl = rk.get("timeframe", cfg["timeframe"])
        use_ma_flt = bool(cfg.get("use_macro_ma", True))
        ma_val_now = rk.get("ma_val", eng["px"])
        ma_bull_now = bool(rk.get("ma_bull", True))
        ma_bear_now = bool(rk.get("ma_bear", True))

        st_bull_conf = (rk.get("st_trend") == 1 and rk.get("kama_bull") and ma_bull_now)
        st_bear_conf = (rk.get("st_trend") == -1 and rk.get("kama_bear") and ma_bear_now)
        conf_status_txt = "BULL CONF 🟢" if st_bull_conf else ("BEAR CONF 🔴" if st_bear_conf else "WAIT / FILTERED 🟡")
        conf_status_col = "#00c891" if st_bull_conf else ("#f03769" if st_bear_conf else "#facc15")
        st_trend_col = "#00c891" if rk.get("st_trend", 1) == 1 else "#f03769"

        if use_ma_flt:
            if eng["px"] > ma_val_now:
                macro_zone_txt = "BUY ZONE 🟢"
                macro_zone_col = "#4ade80"
            else:
                macro_zone_txt = "SELL ZONE 🔴"
                macro_zone_col = "#f87171"
        else:
            macro_zone_txt = "OFF (BOTH)"
            macro_zone_col = "#94a3b8"

        if act_tr:
            t_mult = int(act_tr.get("lot_mult", 1))
            t_lots = int(act_tr.get("lot_size", 1))
            dir_icon = "🟢" if act_tr["type"] == "BUY" else "🔴"
            banner_cls = "lock-buy" if act_tr["type"] == "BUY" else "lock-sell"
            if cfg["use_tpsl_engine"]:
                tp_badge = "🚀 TP2 TRAIL ON" if act_tr.get("tp2_hit") else ("✅ TP1 HIT (SL SAFE)" if act_tr.get("tp1_hit") else "🎯 TARGETS LIVE")
                banner_title = f"{dir_icon} {act_tr['type']} चालू [{tf_lbl} | 📦 {t_lots}L ({t_mult}x)] — {tp_badge}"
                banner_sub = (
                    f"एंट्री: ${act_tr['entry']:,.1f} | TP1: <b style='color:#84cc16;'>${act_tr.get('tp1', 0):,.1f}</b> | "
                    f"TP2: <b style='color:#4ade80;'>${act_tr.get('tp2', 0):,.1f}</b> | "
                    f"SL: <b style='color:#facc15;'>${act_tr.get('sl', 0):,.1f}</b> | Peak: +{act_tr['peak_pts']:.1f}p"
                )
            else:
                banner_title = f"{dir_icon} {act_tr['type']} चालू [{tf_lbl} | 📦 {t_lots}L ({t_mult}x)] — SIGNAL MODE"
                banner_sub = f"एंट्री: ${act_tr['entry']:,.1f} | Peak: +{act_tr['peak_pts']:.1f}p | Base Level: <b>${st_line_px:,.1f} ({st_dist_pts:.0f}p दूर)</b>"
            w_live = act_tr.get("weighted_pts", act_tr["live_pts"])
            right_stat_label = f"LIVE PNL ({t_mult}x = {w_live:+.0f}p)"
            right_stat_val = f"{act_tr['live_pts']:+.1f} Pts"
            right_stat_col = "#4ade80" if act_tr["live_pts"] >= 0 else "#f87171"
        else:
            banner_cls = "lock-wait"
            banner_title = f"⚪ अगले कन्फर्म्ड सिग्नल की प्रतीक्षा ({tf_lbl} | {conf_status_txt})"
            banner_sub = f"Unit: ${box_sz:,.1f} | Macro: ${ma_val_now:,.1f} ({macro_zone_txt}) | Base Level: ${st_line_px:,.1f} ({st_dist_pts:.0f}p दूर)"
            right_stat_label = "BASE DISTANCE"
            right_stat_val = f"{st_dist_pts:.0f} Pts"
            right_stat_col = "#facc15"

        svg_chart_html = build_quant_svg_chart(rk, eng["px"], act_tr, cfg["use_tpsl_engine"], use_ma_flt)

        hist_parts = []
        for h in eng.get("signal_history", []):
            h_cls = "ic-bull" if h["type"] == "BUY" else "ic-bear"
            h_col = "#4ade80" if h["type"] == "BUY" else "#f87171"
            p_col = "#4ade80" if h["live_pts"] >= 0 else "#f87171"
            is_act = "ACTIVE" in h["status"]
            sts_badge = ("🟢 " + h["status"]) if is_act else ("🏁 " + h["status"])
            h_mult = int(h.get("lot_mult", 1))
            h_lots = int(h.get("lot_size", 1))
            w_pts = h.get("weighted_pts", h["live_pts"] * h_mult)
            lot_col = "#facc15" if h_mult > 1 else "#38bdf8"
            lot_tag = f"<span style='background:#1e1b4b; border:1px solid {lot_col}; color:{lot_col}; padding:1px 6px; border-radius:5px; font-size:10.8px; font-weight:800; margin-left:4px;'>📦 {h_lots}L ({h_mult}x)</span>"
            lot_rsn_txt = h.get("lot_reason", "1x Base Lot")

            hist_parts.append(
                f"<div class='item-card {h_cls} hist-card-row'>"
                f"<div style='flex:1; min-width:0;'>"
                f"<b style='color:{h_col}; font-size:13px;'>{h['open_time']} — {h['type']} @ ${h['entry']:,.1f}</b>"
                f"{lot_tag} "
                f"<span style='font-size:11px; color:#facc15;'>[{sts_badge}]</span><br>"
                f"<span style='color:#cbd5e1; font-size:11.8px;'>{h['entry_reason']}</span><br>"
                f"<span style='color:#e9d5ff; font-size:11.3px;'>🧠 {lot_rsn_txt}</span><br>"
                f"<span style='color:#38bdf8; font-size:11.5px;'>{h['exit_reason']}</span>"
                f"</div>"
                f"<div class='hist-pnl-col'>"
                f"<div style='font-size:15px; font-weight:900; color:{p_col};'>{h['live_pts']:+.1f}p</div>"
                f"<div style='font-size:11.3px; font-weight:800; color:#facc15;'>{h_mult}x: {w_pts:+.1f}p</div>"
                f"<div style='font-size:10.6px; color:#94a3b8;'>Peak: +{h['peak_pts']:.1f}p</div>"
                f"</div></div>"
            )
        hist_cards = "".join(hist_parts)

        net_p = bt.get("net_profit", 0.0)
        net_col = "#4ade80" if net_p >= 0 else "#f87171"
        net_dot = "🟢" if net_p >= 0 else "🔴"
        wr_val = bt.get("win_rate", 0.0)
        wr_col = "#4ade80" if wr_val >= 60.0 else "#facc15"
        er_col = "#4ade80" if rk.get("er_ok") else "#f97316"
        mode_lbl = "TP/SL + Trail" if cfg["use_tpsl_engine"] else "Signal Mode"
        tp2_suffix = (" | 🎯 TP2: " + str(bt.get("tp2_hits", 0))) if cfg["use_tpsl_engine"] else ""
        box_mode_lbl = "Auto Dynamic" if cfg["use_auto_box"] else "Manual"
        def_val = float(eng.get("deficit_pts", 0.0))
        def_col = "#f87171" if def_val > 0 else "#4ade80"
        l_stk = int(eng.get("loss_streak", 0))
        tot_trds = bt.get("tot_trades", 0)
        wins_v = bt.get("wins", 0)
        losses_v = bt.get("losses", 0)
        blk_v = bt.get("blocked", 0)
        gp_v = bt.get("gross_profit", 0.0)
        gl_v = bt.get("gross_loss", 0.0)
        brk_v = bt.get("total_brok", 0.0)

        bt_table_html = (
            "<table class='bt-table'>"
            f"<tr><td style='color:#94a3b8;'>QUANT ENGINE ({tf_lbl})</td><td style='text-align:right; font-weight:900; color:{conf_status_col};'>{conf_status_txt}</td></tr>"
            f"<tr><td style='color:#94a3b8;'>Macro Trend Zone</td><td style='text-align:right; font-weight:800; color:{macro_zone_col};'>{macro_zone_txt} (${ma_val_now:,.0f})</td></tr>"
            f"<tr><td style='color:#94a3b8;'>1 Unit | Strength</td><td style='text-align:right; color:{er_col}; font-weight:700;'>{box_sz:.1f} pts | Idx: {rk.get('er', 0):.2f}</td></tr>"
            f"<tr><td style='color:#94a3b8;'>Mode | Filtered</td><td style='text-align:right; color:#38bdf8; font-weight:700;'>{mode_lbl} | 🛡️ {blk_v}</td></tr>"
            f"<tr><td style='color:#94a3b8;'>Total Trades (W / L)</td><td style='text-align:right; color:#f8fafc; font-weight:700;'>{tot_trds} ({wins_v}W / {losses_v}L)</td></tr>"
            f"<tr><td style='color:#94a3b8;'>Win Rate %</td><td style='text-align:right; color:{wr_col}; font-weight:800;'>{wr_val:.1f}%{tp2_suffix}</td></tr>"
            f"<tr><td style='color:#94a3b8;'>Gross Points Won</td><td style='text-align:right; color:#4ade80; font-weight:700;'>+{gp_v:.1f} pts</td></tr>"
            f"<tr><td style='color:#94a3b8;'>Gross Points Lost</td><td style='text-align:right; color:#f87171; font-weight:700;'>-{gl_v:.1f} pts</td></tr>"
            f"<tr><td style='color:#94a3b8;'>Brokerage / Fees</td><td style='text-align:right; color:#fda4af;'>-{brk_v:.1f} pts ({tot_trds} Trds)</td></tr>"
            f"<tr><td style='color:#f8fafc;'>NET PROFIT (Pts)</td><td style='text-align:right; color:{net_col};'>{net_p:+.1f} pts {net_dot}</td></tr>"
            "</table>"
        )

        kama_now = rk.get("kama", 0.0)
        b_bot_now = rk.get("brick_bot", 0.0)
        b_top_now = rk.get("brick_top", 0.0)
        b_stk_now = rk.get("brick_streak", 1)
        bars_cnt = rk.get("bars_loaded", 0)
        cur_lot_sz = eng.get("current_lot_size", 1)
        cur_lot_m = eng.get("current_lot_mult", 1)
        max_lot_cfg = cfg["max_lot_mult"]
        sig_m_txt = cfg["sig_mode"]
        lot_rsn_top = eng.get("last_lot_reason", "")
        last_upd = eng["last_update"]
        px_now = eng["px"]
        hist_len = len(eng.get("signal_history", []))
        macro_leg = f" &nbsp;|&nbsp; <b style='color:#c084fc;'>-- Macro (${ma_val_now:,.0f})</b>" if use_ma_flt else ""

        left_body = (
            f"<div class='lock-banner {banner_cls}'>"
            f"<div style='flex:1; min-width:0;'><div class='banner-title'>{banner_title}</div>"
            f"<div class='banner-sub'>{banner_sub}</div></div>"
            f"<div class='banner-right'>"
            f"<div style='font-size:10.8px; text-transform:uppercase; opacity:0.85;'>{right_stat_label}</div>"
            f"<div class='banner-pnl' style='color:{right_stat_col};'>{right_stat_val}</div>"
            f"<div style='font-size:11px; opacity:0.8;'>● {last_upd}</div></div></div>"

            f"<div class='chart-box'>"
            f"<div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:7px; flex-wrap:wrap; gap:5px;'>"
            f"<span style='font-size:13.5px; font-weight:900; color:#38bdf8;'>📈 PRO QUANT LIVE ENGINE [{tf_lbl}] (Unit: ${box_sz:.1f})</span>"
            f"<span style='font-size:11.2px; color:#cbd5e1;'><b style='color:#e2e8f0;'>━ Price</b> &nbsp;|&nbsp; <b style='color:#22d3ee;'>━ Flow (${kama_now:,.0f})</b> &nbsp;|&nbsp; <b style='color:{st_trend_col};'>━ Base (${st_line_px:,.0f})</b>{macro_leg}</span>"
            f"</div>{svg_chart_html}</div>"

            f"<div class='sub-grid'>"
            f"<div class='card-box'>"
            f"<div class='card-title'><span>⚡ 1. लाइव इंजन एवं ट्रेंड स्टेटस</span><span style='color:{conf_status_col};'>{conf_status_txt}</span></div>"
            f"<div class='stat-row'><span>यूनिट साइज ({box_mode_lbl}):</span><b style='color:#facc15;'>${box_sz:.1f}</b></div>"
            f"<div class='stat-row'><span>मैक्रो ट्रेंड फ़िल्टर:</span><b style='color:{macro_zone_col};'>${ma_val_now:,.1f} ({macro_zone_txt})</b></div>"
            f"<div class='stat-row'><span>सक्रिय ज़ोन (Low – High | Seq):</span><b>${b_bot_now:,.1f} – ${b_top_now:,.1f} (#{b_stk_now})</b></div>"
            f"<div class='stat-row'><span>अडेप्टिव फ्लो एवं इंडेक्स:</span><b style='color:#22d3ee;'>${kama_now:,.1f} | Idx: {rk.get('er', 0):.2f}</b></div>"
            f"<div class='stat-row' style='border:none;'><span>बेस रिवर्सल लेवल:</span><b style='color:{st_trend_col};'>${st_line_px:,.1f} ({st_dist_pts:.0f}p दूर)</b></div>"
            f"</div>"

            f"<div class='card-box'>"
            f"<div class='card-title'><span>🧠 2. लॉट ब्रेन एवं बैकटेस्ट स्कोप</span><span style='color:#facc15;'>Lot: {cur_lot_sz}L ({cur_lot_m}x / Max {max_lot_cfg}x)</span></div>"
            f"<div class='stat-row'><span>कैंडल्स एनालाइज़ की गईं ({tf_lbl}):</span><b>{bars_cnt} कन्फर्म्ड बार्स</b></div>"
            f"<div class='stat-row'><span>सिग्नल मोड:</span><b style='color:#38bdf8;'>{sig_m_txt}</b></div>"
            f"<div class='stat-row'><span>पेंडिंग लॉस डेफिसिट:</span><b style='color:{def_col};'>{-def_val:+.1f} Pts (Streak #{l_stk})</b></div>"
            f"<div style='font-size:11.6px; color:#e9d5ff; margin-top:5px;'>🧠 {lot_rsn_top}</div>"
            f"</div></div>"
        )

        full_html = (
            "<div>"
            "<div class='top-bar'>"
            "<div style='flex:1; min-width:0;'>"
            f"<div class='top-title'>⚡ PRO QUANT V28.4 — ALGO DESK [{tf_lbl}]</div>"
            f"<div class='top-sub'>📐 Unit: <b style='color:#facc15;'>${box_sz:.1f}</b> | 📊 Mode: <b>{mode_lbl}</b> | 🛡️ Macro: <b style='color:{macro_zone_col};'>{macro_zone_txt}</b> | 🎯 Win Rate: <b style='color:{wr_col};'>{wr_val:.1f}% ({wins_v}W/{losses_v}L)</b> | 💰 Net Profit: <b style='color:{net_col};'>{net_p:+.1f} Pts</b></div>"
            "</div>"
            "<div class='top-price-box'>"
            f"<div class='top-price'>BTC: ${px_now:,.1f}</div>"
            f"<div style='color:#4ade80; font-size:12px; font-weight:bold;'>● {last_upd}</div>"
            "</div></div>"

            "<div class='main-grid'>"
            "<div>" + left_body +
            "<div class='history-panel'>"
            "<div style='font-size:13.5px; font-weight:900; color:#4ade80; margin-bottom:8px; border-bottom:1px solid #334155; padding-bottom:6px; display:flex; justify-content:space-between; flex-wrap:wrap; gap:4px;'>"
            f"<span>📜 अल्गो ट्रेड हिस्ट्री [{tf_lbl}] (पिछले {hist_len} ट्रेड)</span>"
            f"<span style='color:{net_col};'>Net: {net_p:+.1f} Pts ({wins_v}W / {losses_v}L)</span>"
            "</div>" + hist_cards + "</div>"
            "</div>"

            "<div class='bt-panel'>"
            "<div style='font-size:14px; font-weight:900; color:#facc15; margin-bottom:10px; border-bottom:1px solid #334155; padding-bottom:6px;'>📊 लाइव परफॉर्मेंस रिपोर्ट</div>"
            + bt_table_html +
            "<div class='item-card ic-ai' style='margin-top:12px;'>"
            "<b>⚙️ एडवांस सेटिंग्स टिप:</b><br>"
            "<span style='color:#cbd5e1;'>बाईं ओर ऊपर <b>&gt;</b> आइकन खोलकर आप रेंज स्केल, मैक्रो ट्रेंड फ़िल्टर, TP/SL यूनिट और AI लॉट सेटिंग्स लाइव बदल सकते हैं।</span>"
            "</div></div></div></div>"
        )
        st.markdown(clean_html(full_html), unsafe_allow_html=True)
    else:
        err_msg = (" (" + str(eng["last_err"]) + ")") if eng.get("last_err") else ""
        tf_wait = eng["cfg"].get("timeframe", "5m")
        st.warning(f"⏳ PRO QUANT V28.4 [{tf_wait}] डेटा लोड हो रहा है... कृपया 2–3 सेकंड प्रतीक्षा करें।{err_msg}")

if hasattr(st, "fragment"):
    @st.fragment(run_every=2)
    def _live_frag():
        render_live_dashboard()
    _live_frag()
else:
    render_live_dashboard()
    time.sleep(2.0)
    st.rerun()
