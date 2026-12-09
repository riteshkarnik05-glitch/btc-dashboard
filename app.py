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
    page_title="Pro Quant V28.0 - AI-Renko Supertrend + KAMA + Multi-TF",
    layout="wide",
    initial_sidebar_state="collapsed"
)

def clean_html(raw_html: str) -> str:
    """Strips leading spaces so Streamlit renders pure HTML/SVG cleanly"""
    return "\n".join(line.lstrip() for line in raw_html.splitlines() if line.strip())

st.markdown(clean_html("""
<style>
.stApp { background-color: #090d16; color: #f8fafc; font-family: 'Inter', sans-serif; }
.block-container { padding-top: 3.4rem !important; padding-bottom: 1.5rem !important; max-width: 98% !important; }
[data-stale="true"], .element-container, .stMarkdown, [data-testid="stAppViewBlockContainer"] * {
    opacity: 1 !important;
    transition: none !important;
    animation: none !important;
    filter: none !important;
}
.top-bar { background: #111827; border: 1px solid #1f2937; border-bottom: 2px solid #38bdf8; padding: 12px 16px; border-radius: 10px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }
.ip-badge-box { background: #0f172a; border: 1px solid #facc15; border-left: 4px solid #facc15; padding: 6px 12px; border-radius: 8px; display: inline-flex; align-items: center; gap: 8px; font-size: 12.5px; color: #f8fafc; width: 100%; }
.ai-badge-box { background: #1e1b4b; border: 1px solid #c084fc; border-left: 4px solid #4ade80; padding: 6px 12px; border-radius: 8px; display: inline-flex; align-items: center; gap: 8px; font-size: 12.5px; color: #f8fafc; width: 100%; }
.delta-badge-box { background: #0f172a; border: 1px solid #38bdf8; border-left: 4px solid #22c55e; padding: 6px 12px; border-radius: 8px; display: inline-flex; align-items: center; gap: 8px; font-size: 12.5px; color: #f8fafc; width: 100%; }
.main-grid { display: grid; grid-template-columns: 1.65fr 1fr; gap: 14px; align-items: start; }
@media (max-width: 1000px) { .main-grid { grid-template-columns: 1fr; } }
.lock-banner { padding: 14px 16px; border-radius: 10px; margin-bottom: 12px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }
.lock-buy { background: #052e16; border: 2px solid #22c55e; color: #4ade80; }
.lock-sell { background: #450a0a; border: 2px solid #ef4444; color: #f87171; }
.lock-wait { background: #1e293b; border: 2px dashed #64748b; color: #cbd5e1; }
.sub-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 12px; }
@media (max-width: 768px) { .sub-grid { grid-template-columns: 1fr; } }
.card-box { background: #111827; border: 1px solid #334155; border-radius: 10px; padding: 13px 15px; }
.card-title { font-size: 12.5px; font-weight: 800; color: #38bdf8; text-transform: uppercase; margin-bottom: 8px; border-bottom: 1px solid #1f2937; padding-bottom: 5px; display: flex; justify-content: space-between; }
.stat-row { display: flex; justify-content: space-between; font-size: 13px; padding: 5px 0; border-bottom: 1px dashed #1f2937; }
.chart-box { background: #0c1220; border: 1px solid #334155; border-top: 3px solid #38bdf8; border-radius: 10px; padding: 12px 14px; margin-bottom: 12px; }
.history-panel { background: #111827; border: 1px solid #334155; border-top: 3px solid #22c55e; border-radius: 10px; padding: 12px 14px; height: 370px; overflow-y: auto; }
.bt-panel { background: #111827; border: 1px solid #334155; border-top: 3px solid #facc15; border-radius: 10px; padding: 12px 14px; height: auto; }
.item-card { background: #090d16; border: 1px solid #1f2937; padding: 10px 12px; border-radius: 7px; margin-bottom: 8px; font-size: 12.5px; line-height: 1.5; }
.ic-bull { border-left: 4px solid #22c55e; }
.ic-bear { border-left: 4px solid #ef4444; }
.ic-warn { border-left: 4px solid #facc15; }
.ic-ai { border-left: 4px solid #c084fc; }
.bt-table { width: 100%; border-collapse: collapse; font-size: 12.8px; }
.bt-table td { padding: 7px 9px; border-bottom: 1px solid #1f2937; }
.bt-table tr:last-child td { border-bottom: none; background: #090d16; font-weight: 900; font-size: 13.5px; }
div.stButton > button { background-color: #1e293b !important; color: #f8fafc !important; border: 1px solid #38bdf8 !important; border-radius: 7px !important; font-weight: 700 !important; width: 100%; margin-top: 2px; }
div.stButton > button:hover { background-color: #38bdf8 !important; color: #090d16 !important; }
</style>
"""), unsafe_allow_html=True)

# ============================================================================
# HARDCODED DELTA EXCHANGE DEMO CREDENTIALS & TIMEFRAME MAP
# ============================================================================
HARDCODED_DELTA_API_KEY = "7KBIKEhD3yjFWO7tmW6golXOrbnAQW"
HARDCODED_DELTA_API_SECRET = "SVGs8vtF6CpNqT0ldyLGgPskGoo7w3QJ24v2ytJqB1CWn2xZIS0U7iBcNFDb"

DELTA_TESTNET_CANDIDATES = [
    ("India Demo", "https://cdn-ind.testnet.deltaex.org"),
    ("Global Demo", "https://testnet-api.delta.exchange")
]

TF_OPTIONS = ["1m", "3m", "5m", "15m", "30m", "1h", "4h"]
TF_MINUTES_MAP = {
    "1m": 1,
    "3m": 3,
    "5m": 5,
    "15m": 15,
    "30m": 30,
    "1h": 60,
    "4h": 240
}

HYPERLIQUID_URL = "https://api.hyperliquid.xyz/info"
delta_order_lock = threading.Lock()

def get_ist_now():
    return datetime.utcnow() + timedelta(hours=5, minutes=30)

def get_ist_time_str():
    return get_ist_now().strftime('%I:%M:%S %p')

def fetch_server_public_ip() -> str:
    for url in ["https://api.ipify.org", "https://checkip.amazonaws.com", "https://ifconfig.me/ip"]:
        try:
            r = requests.get(url, timeout=3.0)
            if r.status_code == 200 and r.text.strip():
                return r.text.strip()
        except Exception:
            continue
    return "Unable to detect IP"

# ============================================================================
# DELTA EXCHANGE DEMO POSITION-VERIFIED EXECUTION ENGINE
# ============================================================================
def get_delta_btc_product_id(base_url: str, cached_id=None) -> int:
    if cached_id:
        return int(cached_id)
    try:
        r = requests.get(f"{base_url}/v2/products", timeout=4.0)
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
        "User-Agent": "pro-quant-v28-0-kama-bot"
    }

def _get_live_delta_btc_position_size(base_url: str, prod_id: int, api_key: str, api_secret: str):
    path = "/v2/positions"
    query_string = f"?product_id={int(prod_id)}"
    try:
        headers = _delta_signed_headers(api_key, api_secret, "GET", path, query_string, "")
        r = requests.get(f"{base_url}{path}{query_string}", headers=headers, timeout=5.0)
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
    return requests.post(f"{base_url}{path}", data=payload_str, headers=headers, timeout=6.0)

def auto_verify_delta_demo_wallet(eng: dict):
    api_key = eng.get("delta_api_key", HARDCODED_DELTA_API_KEY).strip()
    api_secret = eng.get("delta_api_secret", HARDCODED_DELTA_API_SECRET).strip()
    path = "/v2/wallet/balances"
    last_err = "🔴 Delta Connection Failed"

    for env_label, base_url in DELTA_TESTNET_CANDIDATES:
        try:
            headers = _delta_signed_headers(api_key, api_secret, "GET", path, "", "")
            r = requests.get(f"{base_url}{path}", headers=headers, timeout=5.0)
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
                pos_txt = f" | Pos: {live_pos:+d}" if live_pos is not None else ""
                eng["delta_last_status"] = f"🟢 {env_label} OK (Bal: ${usdt_bal:,.1f}{pos_txt})"
                return
            else:
                last_err = f"🔴 {env_label} ({r.status_code}): {r.text[:60]}"
        except Exception as e:
            last_err = f"🔴 {env_label} Err: {str(e)[:50]}"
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
                chk = _get_live_delta_btc_position_size(u, prod_id if u == primary_url else get_delta_btc_product_id(u), api_key, api_secret)
                if chk is not None:
                    active_url = u
                    prod_id = get_delta_btc_product_id(u, eng.get("delta_product_id") if u == primary_url else None)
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
                pos_lbl = f"Pos:{final_pos:+d}" if final_pos is not None else "Closed"
                eng["delta_last_status"] = f"🟢 Delta EXIT OK ({pos_lbl}) @ {ist_now} [{note}]"
                return

            open_side = "buy" if direction == "BUY" else "sell"
            req_size = int(max(1, target_lot))
            res_o = _submit_delta_market_order_sync(active_url, prod_id, api_key, api_secret, open_side, req_size, reduce_only=False)
            if res_o.status_code == 200 and res_o.json().get("success"):
                ord_id = res_o.json().get("result", {}).get("id", "OK")
                time.sleep(0.4)
                actual_pos = _get_live_delta_btc_position_size(active_url, prod_id, api_key, api_secret)
                pos_str = f"Pos:{actual_pos:+d}" if actual_pos is not None else f"Req:{req_size}"
                eng["delta_last_status"] = f"🟢 {open_side.upper()} {req_size}L ({pos_str}) [#{ord_id}] @ {ist_now}"
            else:
                eng["delta_last_status"] = f"🔴 Delta ({res_o.status_code}): {res_o.text[:65]}"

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
        r = requests.get(f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}", timeout=4.0)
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
# AI LOT SIZING ENGINE (CONFIGURABLE MAX LOT CAP: 1x FIXED OR 1x-5x RECOVERY)
# ============================================================================
def quant_lot_sizer(new_dir: str, loss_streak: int, deficit_pts: float, er_val: float, box_size: float, max_mult: int) -> tuple:
    if max_mult <= 1 or deficit_pts <= 0.0:
        return 1, "✅ स्टैंडर्ड 1x Base Lot (कोई पेंडिंग लॉस नहीं या 1x फिक्स मोड सक्रिय)।"
    est_win = max(60.0, box_size * 0.9)
    needed = math.ceil(deficit_pts / est_win)
    er_boost = 1.15 if er_val >= 0.30 else (0.85 if er_val < 0.15 else 1.0)
    final_m = max(1, min(max_mult, int(round(max(2, needed) * er_boost))))
    return final_m, f"⚡ AI रिकवरी लॉट ({final_m}x / Max {max_mult}x): पेंडिंग लॉस (-{deficit_pts:.0f}p, Streak #{loss_streak}) और KAMA ER ({er_val:.2f}) के अनुसार क्वांटिटी सेट की गई।"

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

    prompt = f"""
You are the Risk & Lot-Sizing Brain for an automated BTCUSDT AI-Renko Supertrend + KAMA trading bot.
A confirmed `{new_dir}` signal has triggered on timeframe `{cfg['timeframe']}`.
Decide `lot_multiplier` between `1` and `{max_mult}` (inclusive) to recover past losses cleanly:
- Pending Unrecovered Deficit: -{deficit_pts:.1f} pts (Loss Streak: {loss_streak})
- Current Renko Brick Size: {box_size:.1f} pts | KAMA ER: {er_val:.2f} | Brick Streak: #{rk.get('brick_streak', 1)}
Return ONLY JSON:
{{"lot_multiplier": int, "sizing_reason": "Short 1-line Hindi explanation"}}
"""
    payload = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.15, "maxOutputTokens": 180}}
    for mod in build_auto_model_queue(eng):
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{mod}:generateContent?key={api_key}", json=payload, timeout=5.0)
            if r.status_code == 200:
                parsed = parse_ai_json_safely(r.json()["candidates"][0]["content"]["parts"][0]["text"].strip())
                if parsed and "lot_multiplier" in parsed:
                    eng["active_ai_model"] = f"🟢 {mod}"
                    m = max(1, min(max_mult, int(parsed["lot_multiplier"])))
                    rsn = str(parsed.get("sizing_reason", "")).strip()
                    if rsn:
                        return m, f"🤖 AI Lot Brain ({m}x | {mod}): {rsn}"
        except Exception:
            continue
    return quant_lot_sizer(new_dir, loss_streak, deficit_pts, er_val, box_size, max_mult)

# ============================================================================
# HYPERLIQUID DATA + EXACT PINE SCRIPT ENGINE (AI-RENKO SUPERTREND + KAMA)
# ============================================================================
def fetch_live_btc_price():
    try:
        r = requests.post(HYPERLIQUID_URL, json={"type": "allMids"}, timeout=2.0)
        if r.status_code == 200:
            mids = r.json()
            if isinstance(mids, dict) and "BTC" in mids:
                return float(mids["BTC"])
    except Exception:
        pass
    try:
        r2 = requests.post(HYPERLIQUID_URL, json={"type": "l2Book", "coin": "BTC"}, timeout=2.0)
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
    """Exact Pine Script 2-pole Gaussian filter: f_gaussianFilter(src, len)"""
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
    """
    Faithful Python translation of Pine Script 'AI-Renko Supertrend + KAMA':
    - Supports selectable timeframes (1m, 3m, 5m, 15m, 30m, 1h, 4h)
    - Daily ATR(5)[1] / rangeDivisor Auto Box Size (non-repainting) or Manual Box
    - 2-pole Gaussian smoothing (70% close + 30% smoothClose)
    - Renko Brick Engine + Renko Supertrend (stFactor)
    - KAMA + Efficiency Ratio (ER) filter
    - Pending Flip Tracking + Brick Step Mode (Max Streak Filter)
    - Mode B (TP1/TP2/SL + Trail Beyond TP2 + Anti-Wick SL) & Mode A (Flip-to-Flip)
    """
    try:
        tf = cfg["timeframe"]
        tf_min = TF_MINUTES_MAP.get(tf, 5)
        now_ms = int(time.time() * 1000)

        # Fetch ~1500 bars for selected timeframe (capped nicely for speed & depth)
        bars_to_fetch = 1500 if tf_min <= 15 else (1000 if tf_min <= 60 else 600)
        start_ms = now_ms - (bars_to_fetch * tf_min * 60 * 1000)

        r_tf = requests.post(
            HYPERLIQUID_URL,
            json={"type": "candleSnapshot", "req": {"coin": "BTC", "interval": tf, "startTime": start_ms, "endTime": now_ms}},
            timeout=6.0
        )
        if r_tf.status_code != 200 or len(r_tf.json()) < 40:
            return None

        # Non-repainting: use only confirmed closed candles ([:-1])
        closed_bars = r_tf.json()[:-1]
        opens = [float(b["o"]) for b in closed_bars]
        highs = [float(b["h"]) for b in closed_bars]
        lows = [float(b["l"]) for b in closed_bars]
        closes = [float(b["c"]) for b in closed_bars]
        bar_times = [int(b["t"]) for b in closed_bars]
        n = len(closes)

        # Fetch Daily candles for macro ATR(atrPeriod)[1] (non-repainting previous day ATR)
        daily_atr_map = []  # list of (day_close_ts_ms, atr_val)
        atr_period = max(1, int(cfg["atr_period"]))
        try:
            d_days = max(35, int((now_ms - start_ms) / 86400000) + atr_period + 15)
            d_start = now_ms - (d_days * 86400 * 1000)
            r_d = requests.post(
                HYPERLIQUID_URL,
                json={"type": "candleSnapshot", "req": {"coin": "BTC", "interval": "1d", "startTime": d_start, "endTime": now_ms}},
                timeout=5.0
            )
            if r_d.status_code == 200 and len(r_d.json()) >= atr_period + 2:
                d_bars = r_d.json()
                d_h = [float(b["h"]) for b in d_bars]
                d_l = [float(b["l"]) for b in d_bars]
                d_c = [float(b["c"]) for b in d_bars]
                d_atr = compute_wilder_atr(d_h, d_l, d_c, atr_period)
                # Map each completed daily bar's end time (t + 86400s) -> its ATR value
                for idx_d in range(len(d_bars) - 1):
                    end_ts_d = int(d_bars[idx_d]["t"]) + 86400 * 1000
                    if d_atr[idx_d] is not None:
                        daily_atr_map.append((end_ts_d, d_atr[idx_d]))
        except Exception:
            pass

        atr14_arr = compute_wilder_atr(highs, lows, closes, 14)
        smooth_arr = compute_gaussian_filter(closes, int(cfg["gauss_period"]))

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

        # State variables matching Pine Script
        brick_top = closes[0]
        brick_bot = closes[0] - manual_box
        brick_dir = 1
        brick_streak = 1

        support_band = None
        resistance_band = None
        st_trend = 1

        ksrc_hist = []
        kama = None
        fast_sc = 2.0 / (2.0 + 1.0)
        slow_sc = 2.0 / (30.0 + 1.0)

        # Backtest state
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

            # Advance non-repainting daily ATR pointer
            while d_ptr < len(daily_atr_map) and daily_atr_map[d_ptr][0] <= t_ms:
                cur_macro_atr = daily_atr_map[d_ptr][1]
                d_ptr += 1

            safe_range = cur_macro_atr if cur_macro_atr is not None else ((atr14_arr[i] or 50.0) * 10.0)
            calc_auto_box = safe_range / range_div
            box_size = max(calc_auto_box if use_auto_box else manual_box, 0.2)

            eval_price = (c_bar * 0.70 + smooth_arr[i] * 0.30) if use_gauss else c_bar

            brick_turned = False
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
                        brick_turned = True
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
                        brick_turned = True
                        brick_streak = steps
                    else:
                        brick_streak += steps
                    brick_dir = -1

            r_close = brick_top if brick_dir == 1 else brick_bot

            # Step 2: Renko Supertrend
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

            # Step 3: KAMA & ER
            k_src = r_close if kama_src_type == "Renko Brick (rClose)" else c_bar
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

            # Step 4: Pending Flip Tracking & Triggers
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

            trig_flip_buy = pending_flip_buy and st_trend == 1 and kama_bull and (c_bar > o_bar)
            trig_flip_sell = pending_flip_sell and st_trend == -1 and kama_bear and (c_bar < o_bar)

            allow_step = (sig_mode == "ST Flip + Brick Step + KAMA")
            streak_ok = (not use_streak_flt) or (brick_streak <= max_brick_streak)
            trig_step_buy = allow_step and (not trig_flip_buy) and st_trend == 1 and brick_step_up and kama_bull and (c_bar > o_bar) and streak_ok
            trig_step_sell = allow_step and (not trig_flip_sell) and st_trend == -1 and brick_step_dn and kama_bear and (c_bar < o_bar) and streak_ok

            dt_ist = datetime.utcfromtimestamp(t_ms / 1000.0) + timedelta(hours=5, minutes=30)
            b_ist_short = dt_ist.strftime('%d %b %I:%M %p') if tf_min >= 15 else dt_ist.strftime('%I:%M %p')
            b_ist_full = dt_ist.strftime('%d %b %I:%M:%S %p') if tf_min >= 15 else dt_ist.strftime('%I:%M:%S %p')

            algo_buy_trig = False
            algo_sell_trig = False

            # --- MODE A: SIGNAL-TO-SIGNAL (FLIP-TO-FLIP) ---
            if not use_tpsl:
                if trade_dir != 0 and trade_records and "ACTIVE" in trade_records[-1]["status"]:
                    cur_tr = trade_records[-1]
                    fav_px = h_bar if trade_dir == 1 else l_bar
                    cur_fav = (fav_px - entry_price) if trade_dir == 1 else (entry_price - fav_px)
                    cur_tr["peak_pts"] = round(max(cur_tr["peak_pts"], cur_fav), 1)
                    cur_tr["live_pts"] = round((c_bar - entry_price) if trade_dir == 1 else (entry_price - c_bar), 1)
                    cur_tr["weighted_pts"] = round(cur_tr["live_pts"] * cur_tr["lot_mult"], 1)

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
                            prev_tr["status"] = f"FLIPPED TO {sig_dir} @ ${c_bar:,.1f} ({b_ist_short})"
                            prev_tr["exit_reason"] = f"विपरीत {sig_dir} सिग्नल पर ${c_bar:,.1f} पर बंद हुआ ({pnl_pts:+.1f}p | {prev_tr['lot_mult']}x: {pnl_pts*prev_tr['lot_mult']:+.1f}p)"
                            _update_deficit(pnl_pts, prev_tr["lot_mult"])

                        l_mult, l_rsn = quant_lot_sizer(sig_dir, sim_loss_streak, sim_deficit_pts, er, box_size, max_lot_mult)
                        trade_dir = 1 if is_new_buy else -1
                        entry_bar = i
                        entry_price = c_bar
                        last_sig_bar_ts = t_ms
                        last_sig_dir = sig_dir
                        last_sig_price = c_bar
                        last_sig_time_str = b_ist_full
                        last_sig_kind = "ST FLIP + KAMA"

                        trade_records.append({
                            "open_ts": t_ms / 1000.0,
                            "bar_ts": t_ms,
                            "open_time": b_ist_full,
                            "close_time": "",
                            "type": sig_dir,
                            "sig_kind": "ST FLIP + KAMA",
                            "entry": round(c_bar, 1),
                            "tp1": 0.0, "tp2": 0.0, "sl": round(st_line, 1), "hard_sl": 0.0,
                            "tp1_hit": False, "tp2_hit": False,
                            "box_at_entry": round(box_size, 1),
                            "lot_mult": l_mult,
                            "lot_size": base_lot_int * l_mult,
                            "lot_reason": l_rsn,
                            "live_pts": 0.0, "weighted_pts": 0.0, "peak_pts": 0.0,
                            "status": "ACTIVE (FLIP-TO-FLIP)",
                            "entry_reason": f"🔥 ST Flip + KAMA {sig_dir} (Box: ${box_size:.0f} | ER: {er:.2f} | ST: ${st_line:,.1f})",
                            "exit_reason": f"चालू है — विपरीत सिग्नल आने पर बंद होगा (ST: ${st_line:,.1f})"
                        })

            # --- MODE B: TP1 / TP2 / SL + TRAILING (EXACT PINE SCRIPT) ---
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
                        cur_tr["exit_reason"] = f"✅ TP1 (+{locked_tp1_pts:.1f}p) हिट! SL सुरक्षित होकर ${stop_price:,.1f} पर आया — TP2 रनर चालू..."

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
                            cur_tr["status"] = f"🎯 TP2 HIT @ ${tp2_price:,.1f} ({b_ist_short})"
                            cur_tr["exit_reason"] = f"🎯 TP2 टारगेट (+{locked_tp2_pts:.1f}p) पूरा! (Net Credit: +{eff_pts:.1f}p)"
                            _update_deficit(eff_pts, cur_tr["lot_mult"])
                            trade_dir = 0
                        else:
                            lock_floor = (tp2_price - box_size * 0.35) if trade_dir == 1 else (tp2_price + box_size * 0.35)
                            stop_price = max(stop_price, lock_floor) if trade_dir == 1 else min(stop_price, lock_floor)
                            cur_tr["sl"] = round(stop_price, 1)
                            cur_tr["exit_reason"] = f"🚀 TP2 (+{locked_tp2_pts:.1f}p) पार! प्रॉफिट ट्रेलिंग चालू (SL: ${stop_price:,.1f})"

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
                            cur_tr["status"] = f"🚀 TRAIL EXIT @ ${exit_px:,.1f} ({b_ist_short})"
                            cur_tr["exit_reason"] = f"🚀 TP2 ट्रेलिंग प्रॉफिट बुक: +{total_run_pts:.1f}p (Peak: +{cur_tr['peak_pts']:.1f}p)"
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
                                cur_tr["status"] = f"❌ SL HIT @ ${c_bar:,.1f} ({b_ist_short})"
                                cur_tr["exit_reason"] = f"❌ Anti-Wick/Renko SL हिट: -{actual_loss:.1f}p ({cur_tr['lot_mult']}x: {-actual_loss*cur_tr['lot_mult']:.1f}p)"
                                _update_deficit(-actual_loss, cur_tr["lot_mult"])
                            else:
                                cur_tr["live_pts"] = round(locked_tp1_pts, 1)
                                cur_tr["weighted_pts"] = round(locked_tp1_pts * cur_tr["lot_mult"], 1)
                                cur_tr["close_time"] = b_ist_full
                                cur_tr["status"] = f"✅ TP1 BOOKED / BE EXIT ({b_ist_short})"
                                cur_tr["exit_reason"] = f"✅ TP1 (+{locked_tp1_pts:.1f}p) पहले ही बुक हो चुका था — शेष हिस्सा सुरक्षित बंद।"
                                _update_deficit(locked_tp1_pts, cur_tr["lot_mult"])
                            trade_dir = 0

                # Open New Trade in Mode B
                can_open = (trade_dir == 0) or (tp1_reached and (trig_flip_buy or trig_flip_sell))
                if can_open and (trig_flip_buy or trig_step_buy or trig_flip_sell or trig_step_sell):
                    if trade_dir != 0 and trade_records and "ACTIVE" in trade_records[-1]["status"]:
                        prev_tr = trade_records[-1]
                        prev_tr["live_pts"] = round(locked_tp1_pts, 1)
                        prev_tr["weighted_pts"] = round(locked_tp1_pts * prev_tr["lot_mult"], 1)
                        prev_tr["close_time"] = b_ist_full
                        prev_tr["status"] = f"✅ TP1 BOOKED + FLIP ({b_ist_short})"
                        _update_deficit(locked_tp1_pts, prev_tr["lot_mult"])

                    is_long = trig_flip_buy or trig_step_buy
                    algo_buy_trig = is_long
                    algo_sell_trig = not is_long
                    sig_dir = "BUY" if is_long else "SELL"
                    s_kind = "ST FLIP + KAMA" if (trig_flip_buy or trig_flip_sell) else f"BRICK STEP #{brick_streak} + KAMA"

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
                        "entry_reason": f"🔥 {s_kind} {sig_dir} (Box: ${box_size:.0f} | ER: {er:.2f})",
                        "exit_reason": f"चालू है — TP1: ${tp1_price:,.1f} | TP2: ${tp2_price:,.1f} | SL: ${stop_price:,.1f}"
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
# PURE SVG LIVE CHART (RENKO BRICK STEP + SUPERTREND + KAMA + TP1/TP2/SL)
# ============================================================================
def build_renko_kama_svg_chart(rk: dict, live_px: float, active_tr: dict, use_tpsl: bool) -> str:
    pts = rk.get("chart_points", [])
    if len(pts) < 5:
        return "<div style='text-align:center; color:#64748b; padding:60px;'>📊 लाइव चार्ट डेटा तैयार हो रहा है...</div>"

    w, h = 920, 330
    pad_l, pad_r, pad_t, pad_b = 18, 90, 22, 28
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

    min_y, max_y = min(all_y), max(all_y)
    span_y = max(50.0, max_y - min_y)
    min_y -= span_y * 0.07
    max_y += span_y * 0.07
    span_y = max_y - min_y

    def to_x(idx, total):
        return pad_l + (idx / max(1, total - 1)) * plot_w

    def to_y(val):
        return pad_t + plot_h - ((val - min_y) / span_y) * plot_h

    n = len(pts)
    grid_svg = ""
    for i in range(5):
        gy = pad_t + (i / 4.0) * plot_h
        gval = max_y - (i / 4.0) * span_y
        grid_svg += f"<line x1='{pad_l}' y1='{gy:.1f}' x2='{w - pad_r}' y2='{gy:.1f}' stroke='#1e293b' stroke-dasharray='3,3' stroke-width='1'/>"
        grid_svg += f"<text x='{w - pad_r + 6}' y='{gy + 4:.1f}' fill='#94a3b8' font-size='10.5' font-family='monospace'>${gval:,.0f}</text>"

    for idx_pos in [0, n // 3, (2 * n) // 3, n - 1]:
        if 0 <= idx_pos < n:
            tx = to_x(idx_pos, n)
            grid_svg += f"<text x='{tx:.1f}' y='{h - 6}' fill='#64748b' font-size='10' text-anchor='middle'>{pts[idx_pos]['time']}</text>"

    price_coords = []
    kama_segments = ""
    brick_segments = ""
    st_segments = ""
    markers_svg = ""

    for i, p in enumerate(pts):
        x1 = to_x(i, n)
        yc = to_y(p["close"])
        yst = to_y(p["st"])
        yk = to_y(p["kama"])
        yr = to_y(p["rclose"])
        price_coords.append(f"{x1:.1f},{yc:.1f}")

        if i > 0:
            x0 = to_x(i - 1, n)
            yst0 = to_y(pts[i - 1]["st"])
            yk0 = to_y(pts[i - 1]["kama"])
            yr0 = to_y(pts[i - 1]["rclose"])

            # Supertrend line
            st_col = "#00c891" if p["trend"] == 1 else "#f03769"
            if p["trend"] == pts[i - 1]["trend"]:
                st_segments += f"<path d='M {x0:.1f} {yst0:.1f} L {x1:.1f} {yst0:.1f} L {x1:.1f} {yst:.1f}' stroke='{st_col}' stroke-width='2.6' fill='none'/>"
            else:
                st_segments += f"<line x1='{x1:.1f}' y1='{yst:.1f}' x2='{x1:.1f}' y2='{yst:.1f}' stroke='{st_col}' stroke-width='2.6'/>"

            # Renko Brick Step-Line
            br_col = "#00c891" if p["bdir"] == 1 else "#f03769"
            brick_segments += f"<path d='M {x0:.1f} {yr0:.1f} L {x1:.1f} {yr0:.1f} L {x1:.1f} {yr:.1f}' stroke='{br_col}' stroke-width='1.1' opacity='0.55' fill='none'/>"

            # KAMA Line
            k_col = "#f97316" if not p["er_ok"] else ("#22d3ee" if p["kama_up"] else "#facc15")
            kama_segments += f"<line x1='{x0:.1f}' y1='{yk0:.1f}' x2='{x1:.1f}' y2='{yk:.1f}' stroke='{k_col}' stroke-width='1.8'/>"

        if p.get("sig") == "BUY":
            markers_svg += (
                f"<polygon points='{x1:.1f},{yst - 2:.1f} {x1 - 6:.1f},{yst + 11:.1f} {x1 + 6:.1f},{yst + 11:.1f}' fill='#00c891' stroke='#052e16' stroke-width='1'/>"
                f"<text x='{x1:.1f}' y='{yst + 22:.1f}' fill='#4ade80' font-size='9.5' font-weight='bold' text-anchor='middle'>BUY</text>"
            )
        elif p.get("sig") == "SELL":
            markers_svg += (
                f"<polygon points='{x1:.1f},{yst + 2:.1f} {x1 - 6:.1f},{yst - 11:.1f} {x1 + 6:.1f},{yst - 11:.1f}' fill='#f03769' stroke='#450a0a' stroke-width='1'/>"
                f"<text x='{x1:.1f}' y='{yst - 14:.1f}' fill='#f87171' font-size='9.5' font-weight='bold' text-anchor='middle'>SELL</text>"
            )

    lvl_svg = ""
    if active_tr:
        ent_v = float(active_tr.get("entry", 0.0) or 0.0)
        if ent_v > 0:
            ye = to_y(ent_v)
            lvl_svg += f"<line x1='{pad_l}' y1='{ye:.1f}' x2='{w - pad_r}' y2='{ye:.1f}' stroke='#60a5fa' stroke-dasharray='4,3' stroke-width='1.3'/>"
        if use_tpsl:
            tp1_v = float(active_tr.get("tp1", 0.0) or 0.0)
            tp2_v = float(active_tr.get("tp2", 0.0) or 0.0)
            sl_v = float(active_tr.get("sl", 0.0) or 0.0)
            if tp1_v > 0:
                y1 = to_y(tp1_v)
                lvl_svg += f"<line x1='{pad_l}' y1='{y1:.1f}' x2='{w - pad_r}' y2='{y1:.1f}' stroke='#84cc16' stroke-width='1.2' opacity='0.8'/>"
            if tp2_v > 0:
                y2 = to_y(tp2_v)
                lvl_svg += f"<line x1='{pad_l}' y1='{y2:.1f}' x2='{w - pad_r}' y2='{y2:.1f}' stroke='#22c55e' stroke-dasharray='3,3' stroke-width='1.6'/>"
            if sl_v > 0:
                ys = to_y(sl_v)
                sl_c = "#facc15" if active_tr.get("tp1_hit") else "#ef4444"
                lvl_svg += (
                    f"<line x1='{pad_l}' y1='{ys:.1f}' x2='{w - pad_r}' y2='{ys:.1f}' stroke='{sl_c}' stroke-dasharray='6,3' stroke-width='1.8'/>"
                    f"<rect x='{w - pad_r + 2}' y='{ys - 8:.1f}' width='84' height='16' rx='3' fill='{sl_c}'/>"
                    f"<text x='{w - pad_r + 44}' y='{ys + 3.5:.1f}' fill='#090d16' font-size='9.5' font-weight='bold' text-anchor='middle'>SL ${sl_v:,.0f}</text>"
                )

    price_poly = f"<polyline points='{' '.join(price_coords)}' fill='none' stroke='#e2e8f0' stroke-width='1.4' opacity='0.85'/>"
    y_live = to_y(live_px)
    y_st_now = to_y(rk.get("st_line", live_px))
    st_now_col = "#00c891" if rk.get("st_trend", 1) == 1 else "#f03769"

    live_tags = (
        f"<circle cx='{to_x(n - 1, n):.1f}' cy='{y_live:.1f}' r='3.5' fill='#38bdf8'/>"
        f"<rect x='{w - pad_r + 2}' y='{y_st_now - 8:.1f}' width='84' height='16' rx='3' fill='{st_now_col}'/>"
        f"<text x='{w - pad_r + 44}' y='{y_st_now + 3.5:.1f}' fill='#090d16' font-size='9.5' font-weight='bold' text-anchor='middle'>ST ${rk.get('st_line', 0):,.0f}</text>"
        f"<rect x='{w - pad_r + 2}' y='{y_live - 8:.1f}' width='84' height='16' rx='3' fill='#38bdf8'/>"
        f"<text x='{w - pad_r + 44}' y='{y_live + 3.5:.1f}' fill='#090d16' font-size='9.5' font-weight='bold' text-anchor='middle'>Px ${live_px:,.0f}</text>"
    )

    return f"""
    <svg viewBox='0 0 {w} {h}' style='width:100%; height:auto; background:#090d16; border-radius:8px; display:block;'>
        {grid_svg}
        {brick_segments}
        {kama_segments}
        {st_segments}
        {lvl_svg}
        {price_poly}
        {markers_svg}
        {live_tags}
    </svg>
    """

# ============================================================================
# 24x7 BACKGROUND WORKER (MULTI-TIMEFRAME SYNC + DELTA ORDER EXECUTION)
# ============================================================================
def _cfg_signature(cfg: dict) -> str:
    return json.dumps(cfg, sort_keys=True)

def background_worker(eng, worker_id):
    last_cfg_sig = ""
    threading.Thread(target=auto_verify_delta_demo_wallet, args=(eng,), daemon=True).start()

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

                # Update live active trade PnL every second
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
                        prev_sig_ts = eng.get("last_handled_sig_ts", 0)
                        prev_active = eng.get("active_trade")
                        eng["renko"] = rk_data
                        eng["signal_history"] = rk_data.get("trade_records", [])
                        eng["loss_streak"] = rk_data.get("sim_loss_streak", 0)
                        eng["deficit_pts"] = rk_data.get("sim_deficit_pts", 0.0)

                        latest_tr = eng["signal_history"][0] if eng["signal_history"] else None
                        new_active = latest_tr if (latest_tr and "ACTIVE" in latest_tr["status"]) else None

                        if cfg_changed or prev_sig_ts == 0:
                            # Initial sync or user changed TF/settings: sync dashboard without firing historical Delta orders
                            eng["last_handled_sig_ts"] = rk_data.get("last_sig_bar_ts", 0)
                            eng["active_trade"] = new_active
                            if new_active:
                                eng["current_lot_mult"] = new_active.get("lot_mult", 1)
                                eng["current_lot_size"] = new_active.get("lot_size", cfg_snap["base_lot"])
                                eng["last_lot_reason"] = new_active.get("lot_reason", "")
                        else:
                            # Live confirmed candle events -> execute on Delta Demo!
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
                                    note=f"{new_active['sig_kind']} {new_active['type']}"
                                )

                            elif prev_active is not None and new_active is None:
                                # Active trade closed on confirmed bar (SL / TP2 / Trail) -> close Delta Demo position!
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
                                # Keep active trade synced (updated SL / TP1 / TP2 status)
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
        time.sleep(1)

@st.cache_resource
def get_master_engine_v28_0():
    wid = int(time.time() * 1000)
    srv_ip = fetch_server_public_ip()
    eng = {
        "worker_id": wid, "px": 0.0, "last_update": "--:--:--",
        "server_ip": srv_ip,
        "delta_base_url": "https://cdn-ind.testnet.deltaex.org",
        "delta_api_key": HARDCODED_DELTA_API_KEY,
        "delta_api_secret": HARDCODED_DELTA_API_SECRET,
        "delta_enabled": True,
        "delta_product_id": None,
        "delta_last_status": "⏳ Delta Demo Connecting...",
        "cfg": {
            "timeframe": "5m",
            "sig_mode": "ST Flip + Brick Step + KAMA",
            "use_streak_filter": True,
            "max_brick_streak": 4,
            "use_auto_box": True,
            "atr_period": 5,
            "range_divisor": 10.0,
            "manual_box": 150.0,
            "st_factor": 3.0,
            "use_gaussian": True,
            "gauss_period": 20,
            "kama_src_type": "Renko Brick (rClose)",
            "kama_len": 27,
            "use_kama_er": False,
            "min_kama_er": 0.20,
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
        "last_lot_reason": "✅ AI-Renko Supertrend + KAMA इंजन सक्रिय।",
        "signal_history": [], "active_trade": None,
        "last_kline_ts": 0.0, "last_handled_sig_ts": 0,
        "renko": {},
        "available_models": [], "models_fetched": False,
        "active_ai_model": "🔍 Auto-Scanning Models...",
        "sound_event": {"id": 0.0, "type": "BULL"},
        "api_key": "", "last_err": None
    }
    threading.Thread(target=background_worker, args=(eng, wid), daemon=True).start()
    return eng

eng = get_master_engine_v28_0()

try:
    if "GEMINI_API_KEY" in st.secrets:
        eng["api_key"] = str(st.secrets["GEMINI_API_KEY"]).strip()
except Exception:
    pass

if not eng.get("models_fetched"):
    eng["available_models"] = fetch_available_api_models(eng.get("api_key", ""))
    if eng["available_models"]:
        eng["active_ai_model"] = f"🟢 {eng['available_models'][0]} (Auto)"
    eng["models_fetched"] = True

if "last_played_sound_id" not in st.session_state:
    st.session_state["last_played_sound_id"] = 0.0

# ============================================================================
# COLLAPSED SIDEBAR: FULL PINE SCRIPT PARAMETERS
# ============================================================================
with st.sidebar:
    st.markdown("### ⚙️ Renko ST + KAMA सेटिंग्स")
    st.caption("स्टेप 1: रैंकों बॉक्स और सुपरट्रेंड")
    eng["cfg"]["use_auto_box"] = st.checkbox("Auto Box Size (Daily ATR-5)", value=eng["cfg"]["use_auto_box"])
    eng["cfg"]["atr_period"] = int(st.number_input("Daily ATR पीरियड", min_value=1, max_value=30, value=int(eng["cfg"]["atr_period"])))
    eng["cfg"]["range_divisor"] = float(st.number_input("रेंज डिवाइजर (10=बड़ा, 15=मीडियम, 20=छोटा)", min_value=1.0, max_value=60.0, value=float(eng["cfg"]["range_divisor"]), step=1.0))
    eng["cfg"]["manual_box"] = float(st.number_input("मैनुअल बॉक्स साइज (Auto बंद होने पर)", min_value=10.0, max_value=2000.0, value=float(eng["cfg"]["manual_box"]), step=10.0))
    eng["cfg"]["st_factor"] = float(st.number_input("रैंकों सुपरट्रेंड मल्टीप्लायर (ब्रिक्स)", min_value=1.0, max_value=8.0, value=float(eng["cfg"]["st_factor"]), step=0.5))
    eng["cfg"]["use_gaussian"] = st.checkbox("Gaussian स्मूदिंग चालू रखें", value=eng["cfg"]["use_gaussian"])
    eng["cfg"]["gauss_period"] = int(st.number_input("Gaussian पीरियड", min_value=2, max_value=100, value=int(eng["cfg"]["gauss_period"])))

    st.divider()
    st.caption("स्टेप 2: KAMA एवं स्ट्रीक फ़िल्टर")
    eng["cfg"]["kama_src_type"] = st.selectbox("KAMA सोर्स", ["Renko Brick (rClose)", "Candle Close"], index=0 if eng["cfg"]["kama_src_type"] == "Renko Brick (rClose)" else 1)
    eng["cfg"]["kama_len"] = int(st.number_input("KAMA पीरियड", min_value=5, max_value=100, value=int(eng["cfg"]["kama_len"])))
    eng["cfg"]["use_kama_er"] = st.checkbox("KAMA साइडवेज़ (ER) फ़िल्टर", value=eng["cfg"]["use_kama_er"])
    eng["cfg"]["min_kama_er"] = float(st.number_input("न्यूनतम KAMA ER", min_value=0.05, max_value=0.60, value=float(eng["cfg"]["min_kama_er"]), step=0.05))
    eng["cfg"]["use_streak_filter"] = st.checkbox("Max Brick Streak Filter", value=eng["cfg"]["use_streak_filter"])
    eng["cfg"]["max_brick_streak"] = int(st.number_input("अधिकतम लगातार ब्रिक्स", min_value=2, max_value=12, value=int(eng["cfg"]["max_brick_streak"])))

    st.divider()
    st.caption("स्टेप 3: TP / SL / ट्रेलिंग / ब्रोकरेज")
    eng["cfg"]["tp1_bricks"] = float(st.number_input("TP1 टारगेट (ब्रिक्स)", min_value=0.4, max_value=5.0, value=float(eng["cfg"]["tp1_bricks"]), step=0.05))
    eng["cfg"]["tp2_bricks"] = float(st.number_input("TP2 रनर टारगेट (ब्रिक्स)", min_value=1.0, max_value=10.0, value=float(eng["cfg"]["tp2_bricks"]), step=0.1))
    eng["cfg"]["sl_bricks"] = float(st.number_input("Stop Loss दूरी (ब्रिक्स)", min_value=0.5, max_value=5.0, value=float(eng["cfg"]["sl_bricks"]), step=0.1))
    eng["cfg"]["use_trail_beyond_tp2"] = st.checkbox("TP2 के बाद प्रॉफिट ट्रेलिंग", value=eng["cfg"]["use_trail_beyond_tp2"])
    eng["cfg"]["trail_lock_bricks"] = float(st.number_input("TP2 ट्रेलिंग गैप (ब्रिक्स)", min_value=0.3, max_value=3.0, value=float(eng["cfg"]["trail_lock_bricks"]), step=0.1))
    eng["cfg"]["anti_wick_sl"] = st.checkbox("Anti-Wick Renko SL", value=eng["cfg"]["anti_wick_sl"])
    eng["cfg"]["brok_pts"] = float(st.number_input("ब्रोकरेज/फीस प्रति ट्रेड (Pts)", min_value=0.0, max_value=100.0, value=float(eng["cfg"]["brok_pts"]), step=1.0))

    st.divider()
    st.caption("स्टेप 4: Delta Demo लॉट और AI रिकवरी")
    eng["delta_enabled"] = st.checkbox("⚡ Delta Demo ऑटो ऑर्डर चालू", value=eng.get("delta_enabled", True))
    eng["cfg"]["base_lot"] = int(st.number_input("Base Lot Size", min_value=1, max_value=20, value=int(eng["cfg"]["base_lot"])))
    eng["cfg"]["max_lot_mult"] = int(st.number_input("AI Max Recovery Multiplier (1 = Fixed)", min_value=1, max_value=5, value=int(eng["cfg"]["max_lot_mult"])))

# ============================================================================
# TOP STATUS BAR: SERVER IP + AI MODEL + DELTA DEMO + REFRESH
# ============================================================================
ip_col1, ip_col2, ip_col3, ip_col4 = st.columns([0.28, 0.28, 0.30, 0.14])
with ip_col1:
    st.markdown(clean_html(f"""
    <div class='ip-badge-box'>
        <span>🌐 <b>Server IP:</b></span>
        <code style='color:#facc15; background:#1e293b; padding:2px 8px; border-radius:5px; font-size:13px; font-weight:900;'>{eng.get('server_ip', '--')}</code>
    </div>
    """), unsafe_allow_html=True)

with ip_col2:
    st.markdown(clean_html(f"""
    <div class='ai-badge-box'>
        <span>🧠 <b>AI Model:</b></span>
        <b style='color:#4ade80; font-size:13px;'>{eng.get('active_ai_model', 'Auto')}</b>
    </div>
    """), unsafe_allow_html=True)

with ip_col3:
    st.markdown(clean_html(f"""
    <div class='delta-badge-box'>
        <span>⚡ <b>Delta Demo:</b></span>
        <span style='color:#38bdf8; font-weight:700;'>{eng.get('delta_last_status', 'Ready')}</span>
    </div>
    """), unsafe_allow_html=True)

with ip_col4:
    if st.button("🔄 Refresh IP"):
        eng["server_ip"] = fetch_server_public_ip()
        threading.Thread(target=auto_verify_delta_demo_wallet, args=(eng,), daemon=True).start()

# ============================================================================
# MAIN QUICK CONTROL BAR: TIMEFRAME + ENTRY MODE + TP/SL TOGGLE + REFRESH + SOUND
# ============================================================================
c_tf, c_mode, c_tpsl, c_ref, c_snd = st.columns([0.15, 0.28, 0.22, 0.21, 0.14])

with c_tf:
    cur_tf_idx = TF_OPTIONS.index(eng["cfg"]["timeframe"]) if eng["cfg"]["timeframe"] in TF_OPTIONS else 2
    eng["cfg"]["timeframe"] = st.selectbox("⏱️ टाइमफ्रेम", TF_OPTIONS, index=cur_tf_idx, label_visibility="collapsed")

with c_mode:
    mode_opts = ["ST Flip + Brick Step + KAMA", "Only ST Flip + KAMA (Clean)"]
    eng["cfg"]["sig_mode"] = st.selectbox("📌 एंट्री मोड", mode_opts, index=0 if eng["cfg"]["sig_mode"] == mode_opts[0] else 1, label_visibility="collapsed")

with c_tpsl:
    eng["cfg"]["use_tpsl_engine"] = st.checkbox("🎯 TP/SL + Trail (बंद = Flip)", value=eng["cfg"]["use_tpsl_engine"])

with c_ref:
    if st.button("🔄 चार्ट / सिग्नल रिफ्रेश"):
        eng["last_kline_ts"] = 0.0

with c_snd:
    sound_enabled = st.checkbox("🔊 साउंड", value=True)

dashboard_slot = st.empty()
audio_slot = st.empty()

while True:
    curr_snd = eng.get("sound_event", {"id": 0.0, "type": "BULL"})
    if sound_enabled and curr_snd["id"] > 0 and curr_snd["id"] != st.session_state["last_played_sound_id"]:
        st.session_state["last_played_sound_id"] = curr_snd["id"]
        b64 = create_sound_b64(curr_snd["type"])
        audio_slot.empty()
        with audio_slot:
            components.html(f'<audio autoplay="true"><source src="data:audio/wav;base64,{b64}" type="audio/wav"></audio>', height=0, width=0)

    rk = eng.get("renko", {})
    if eng["px"] > 0 and rk.get("st_line", 0.0) > 0:
        cfg = eng["cfg"]
        act_tr = eng.get("active_trade")
        bt = rk.get("bt", {})
        st_line_px = rk.get("st_line", eng["px"])
        box_sz = rk.get("box_size", 150.0)
        st_dist_pts = abs(eng["px"] - st_line_px)
        tf_lbl = rk.get("timeframe", cfg["timeframe"])

        st_bull_conf = (rk.get("st_trend") == 1 and rk.get("kama_bull"))
        st_bear_conf = (rk.get("st_trend") == -1 and rk.get("kama_bear"))
        conf_status_txt = "BULL CONF 🟢" if st_bull_conf else ("BEAR CONF 🔴" if st_bear_conf else "WAIT / CHOP 🟡")
        conf_status_col = "#00c891" if st_bull_conf else ("#f03769" if st_bear_conf else "#facc15")
        st_trend_col = "#00c891" if rk.get("st_trend", 1) == 1 else "#f03769"

        if act_tr:
            t_mult = int(act_tr.get("lot_mult", 1))
            t_lots = int(act_tr.get("lot_size", 1))
            banner_cls = "lock-buy" if act_tr["type"] == "BUY" else "lock-sell"
            if cfg["use_tpsl_engine"]:
                tp_badge = "🚀 TP2 TRAIL ON" if act_tr.get("tp2_hit") else ("✅ TP1 HIT (SL SAFE)" if act_tr.get("tp1_hit") else "🎯 TARGETS LIVE")
                banner_title = f"{'🟢' if act_tr['type']=='BUY' else '🔴'} {act_tr['type']} चालू [{tf_lbl} | 📦 {t_lots}L ({t_mult}x)] — {tp_badge}"
                banner_sub = (
                    f"एंट्री: ${act_tr['entry']:,.1f} | TP1: <b style='color:#84cc16;'>${act_tr.get('tp1',0):,.1f}</b> | "
                    f"TP2: <b style='color:#4ade80;'>${act_tr.get('tp2',0):,.1f}</b> | "
                    f"SL: <b style='color:#facc15;'>${act_tr.get('sl',0):,.1f}</b> | Peak: +{act_tr['peak_pts']:.1f}p"
                )
            else:
                banner_title = f"{'🟢' if act_tr['type']=='BUY' else '🔴'} {act_tr['type']} चालू [{tf_lbl} | 📦 {t_lots}L ({t_mult}x)] — FLIP-TO-FLIP"
                banner_sub = f"एंट्री: ${act_tr['entry']:,.1f} | Peak: +{act_tr['peak_pts']:.1f}p | Reversal ST: <b>${st_line_px:,.1f} ({st_dist_pts:.0f}p दूर)</b>"
            right_stat_label = f"LIVE PNL ({t_mult}x = {act_tr.get('weighted_pts', act_tr['live_pts']):+.0f}p)"
            right_stat_val = f"{act_tr['live_pts']:+.1f} Pts"
            right_stat_col = "#4ade80" if act_tr["live_pts"] >= 0 else "#f87171"
        else:
            banner_cls = "lock-wait"
            banner_title = f"⚪ अगले Renko ST + KAMA कन्फर्म्ड सिग्नल की प्रतीक्षा ({tf_lbl} | {conf_status_txt})"
            banner_sub = f"1 Brick: ${box_sz:,.1f} | KAMA: ${rk.get('kama',0):,.1f} (ER: {rk.get('er',0):.2f}) | ST Line: ${st_line_px:,.1f} ({st_dist_pts:.0f}p दूर)"
            right_stat_label = "ST DISTANCE"
            right_stat_val = f"{st_dist_pts:.0f} Pts"
            right_stat_col = "#facc15"

        svg_chart_html = build_renko_kama_svg_chart(rk, eng["px"], act_tr, cfg["use_tpsl_engine"])

        hist_cards = ""
        for h in eng.get("signal_history", []):
            h_cls = "ic-bull" if h["type"] == "BUY" else "ic-bear"
            h_col = "#4ade80" if h["type"] == "BUY" else "#f87171"
            p_col = "#4ade80" if h["live_pts"] >= 0 else "#f87171"
            is_act = "ACTIVE" in h["status"]
            sts_badge = f"🟢 {h['status']}" if is_act else f"🏁 {h['status']}"
            h_mult = int(h.get("lot_mult", 1))
            h_lots = int(h.get("lot_size", 1))
            w_pts = h.get("weighted_pts", h["live_pts"] * h_mult)
            lot_col = "#facc15" if h_mult > 1 else "#38bdf8"
            lot_tag = f"<span style='background:#1e1b4b; border:1px solid {lot_col}; color:{lot_col}; padding:1px 7px; border-radius:5px; font-size:11px; font-weight:800; margin-left:6px;'>📦 {h_lots}L ({h_mult}x)</span>"

            hist_cards += f"""
            <div class='item-card {h_cls}' style='display:flex; justify-content:space-between; align-items:center;'>
                <div>
                    <b style='color:{h_col}; font-size:13.5px;'>{h['open_time']} — {h['type']} @ ${h['entry']:,.1f}</b>
                    {lot_tag}
                    <span style='font-size:11.5px; color:#facc15; margin-left:6px;'>[{sts_badge}]</span><br>
                    <span style='color:#cbd5e1; font-size:12px;'>{h['entry_reason']}</span><br>
                    <span style='color:#e9d5ff; font-size:11.5px;'>🧠 {h.get('lot_reason', '1x Base Lot')}</span><br>
                    <span style='color:#38bdf8; font-size:11.8px;'>{h['exit_reason']}</span>
                </div>
                <div style='text-align:right; min-width:120px;'>
                    <div style='font-size:15.5px; font-weight:900; color:{p_col};'>{h['live_pts']:+.1f}p</div>
                    <div style='font-size:11.5px; font-weight:800; color:#facc15;'>{h_mult}x: {w_pts:+.1f}p</div>
                    <div style='font-size:10.8px; color:#94a3b8;'>Peak: +{h['peak_pts']:.1f}p</div>
                </div>
            </div>
            """

        net_p = bt.get("net_profit", 0.0)
        net_col = "#4ade80" if net_p >= 0 else "#f87171"
        wr_val = bt.get("win_rate", 0.0)
        wr_col = "#4ade80" if wr_val >= 60.0 else "#facc15"
        mode_lbl = "TP/SL + Trail" if cfg["use_tpsl_engine"] else "Flip-to-Flip"

        bt_table_html = f"""
        <table class='bt-table'>
            <tr><td style='color:#94a3b8;'>RENKO ST + KAMA ({tf_lbl})</td><td style='text-align:right; font-weight:900; color:{conf_status_col};'>{conf_status_txt}</td></tr>
            <tr><td style='color:#94a3b8;'>1 Brick | KAMA ER</td><td style='text-align:right; color:{"#4ade80" if rk.get("er_ok") else "#f97316"}; font-weight:700;'>{box_sz:.1f} pts | ER: {rk.get('er', 0):.2f}</td></tr>
            <tr><td style='color:#94a3b8;'>Mode | Blocked</td><td style='text-align:right; color:#38bdf8; font-weight:700;'>{mode_lbl} | 🛡️ {bt.get('blocked', 0)}</td></tr>
            <tr><td style='color:#94a3b8;'>Total Trades (W / L)</td><td style='text-align:right; color:#f8fafc; font-weight:700;'>{bt.get('tot_trades', 0)} ({bt.get('wins', 0)}W / {bt.get('losses', 0)}L)</td></tr>
            <tr><td style='color:#94a3b8;'>Win Rate %</td><td style='text-align:right; color:{wr_col}; font-weight:800;'>{wr_val:.1f}%{f" | 🎯 TP2: {bt.get('tp2_hits', 0)}" if cfg["use_tpsl_engine"] else ""}</td></tr>
            <tr><td style='color:#94a3b8;'>Gross Points Won</td><td style='text-align:right; color:#4ade80; font-weight:700;'>+{bt.get('gross_profit', 0):.1f} pts</td></tr>
            <tr><td style='color:#94a3b8;'>Gross Points Lost</td><td style='text-align:right; color:#f87171; font-weight:700;'>-{bt.get('gross_loss', 0):.1f} pts</td></tr>
            <tr><td style='color:#94a3b8;'>Brokerage / Fees</td><td style='text-align:right; color:#fda4af;'>-{bt.get('total_brok', 0):.1f} pts ({bt.get('tot_trades', 0)} Trds)</td></tr>
            <tr><td style='color:#f8fafc;'>NET PROFIT (Pts)</td><td style='text-align:right; color:{net_col};'>{net_p:+.1f} pts {'🟢' if net_p >= 0 else '🔴'}</td></tr>
        </table>
        """

        left_body = f"""
        <div class='lock-banner {banner_cls}'>
            <div>
                <div style='font-size:18px; font-weight:900;'>{banner_title}</div>
                <div style='font-size:12.5px; margin-top:3px; opacity:0.95;'>{banner_sub}</div>
            </div>
            <div style='text-align:right; min-width:155px;'>
                <div style='font-size:11px; text-transform:uppercase; opacity:0.85;'>{right_stat_label}</div>
                <div style='font-size:23px; font-weight:900; color:{right_stat_col};'>{right_stat_val}</div>
                <div style='font-size:11px; opacity:0.8;'>● {eng['last_update']}</div>
            </div>
        </div>

        <div class='chart-box'>
            <div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:8px; flex-wrap:wrap; gap:6px;'>
                <span style='font-size:14px; font-weight:900; color:#38bdf8;'>
                    📈 AI-RENKO SUPERTREND + KAMA [{tf_lbl}] (Box: ${box_sz:.1f} | ST: {cfg['st_factor']}x | KAMA: {cfg['kama_len']})
                </span>
                <span style='font-size:11.5px; color:#cbd5e1;'>
                    <b style='color:#e2e8f0;'>━ Price</b> &nbsp;|&nbsp;
                    <b style='color:#22d3ee;'>━ KAMA (${rk.get('kama',0):,.0f})</b> &nbsp;|&nbsp;
                    <b style='color:{st_trend_col};'>━ Renko ST (${st_line_px:,.0f})</b>
                </span>
            </div>
            {svg_chart_html}
        </div>

        <div class='sub-grid'>
            <div class='card-box'>
                <div class='card-title'>
                    <span>🧱 1. रैंकों एवं KAMA कन्फर्मेशन</span>
                    <span style='color:{conf_status_col};'>{conf_status_txt}</span>
                </div>
                <div class='stat-row'><span>बॉक्स साइज ({'Auto Daily ATR-5' if cfg['use_auto_box'] else 'Manual'}):</span><b style='color:#facc15;'>${box_sz:.1f} (Daily ATR: ${rk.get('macro_atr',0):.0f})</b></div>
                <div class='stat-row'><span>ब्रिक बॉक्स (Bot – Top | Streak):</span><b>${rk.get('brick_bot',0):,.1f} – ${rk.get('brick_top',0):,.1f} (#{rk.get('brick_streak',1)})</b></div>
                <div class='stat-row'><span>KAMA ({cfg['kama_len']}) & ER:</span><b style='color:#22d3ee;'>${rk.get('kama',0):,.1f} | ER: {rk.get('er',0):.2f}</b></div>
                <div class='stat-row' style='border:none;'><span>SuperTrend लाइन (ST):</span><b style='color:{st_trend_col};'>${st_line_px:,.1f} ({st_dist_pts:.0f}p दूर)</b></div>
            </div>

            <div class='card-box'>
                <div class='card-title'>
                    <span>🧠 2. लॉट ब्रेन एवं बैकटेस्ट स्कोप</span>
                    <span style='color:#facc15;'>Lot: {eng.get('current_lot_size',1)}L ({eng.get('current_lot_mult',1)}x / Max {cfg['max_lot_mult']}x)</span>
                </div>
                <div class='stat-row'><span>कैंडल्स एनालाइज़ की गईं ({tf_lbl}):</span><b>{rk.get('bars_loaded',0)} कन्फर्म्ड बार्स</b></div>
                <div class='stat-row'><span>एंट्री मोड:</span><b style='color:#38bdf8;'>{cfg['sig_mode']}</b></div>
                <div class='stat-row'><span>पेंडिंग लॉस डेफिसिट:</span><b style='color:{"#f87171" if eng.get("deficit_pts",0)>0 else "#4ade80"};'>{-eng.get('deficit_pts',0.0):+.1f} Pts (Streak #{eng.get('loss_streak',0)})</b></div>
                <div style='font-size:11.8px; color:#e9d5ff; margin-top:5px;'>🧠 {eng.get('last_lot_reason','')}</div>
            </div>
        </div>
        """

        dashboard_slot.markdown(clean_html(f"""
        <div>
            <div class='top-bar'>
                <div>
                    <div style='font-size:19px; font-weight:900; color:#38bdf8;'>⚡ PRO QUANT V28.0 — AI-RENKO SUPERTREND + KAMA [{tf_lbl}]</div>
                    <div style='font-size:12.5px; color:#94a3b8; margin-top:2px;'>
                        🧱 Box: <b style='color:#facc15;'>${box_sz:.1f}</b> |
                        📊 Mode: <b>{mode_lbl}</b> |
                        🎯 Win Rate: <b style='color:{wr_col};'>{wr_val:.1f}% ({bt.get('wins',0)}W/{bt.get('losses',0)}L)</b> |
                        💰 Net Profit: <b style='color:{net_col};'>{net_p:+.1f} Pts</b>
                    </div>
                </div>
                <div style='text-align:right;'>
                    <div style='font-size:21px; font-weight:900; color:#f8fafc;'>BTC: ${eng['px']:,.1f}</div>
                    <div style='color:#4ade80; font-size:12px; font-weight:bold;'>● {eng['last_update']}</div>
                </div>
            </div>

            <div class='main-grid'>
                <div>
                    {left_body}
                    <div class='history-panel'>
                        <div style='font-size:14px; font-weight:900; color:#4ade80; margin-bottom:8px; border-bottom:1px solid #334155; padding-bottom:6px; display:flex; justify-content:space-between; flex-wrap:wrap;'>
                            <span>📜 AI-Renko ST + KAMA ट्रेड हिस्ट्री [{tf_lbl}] (पिछले {len(eng.get('signal_history',[]))} ट्रेड)</span>
                            <span style='color:{net_col};'>Net: {net_p:+.1f} Pts ({bt.get('wins',0)}W / {bt.get('losses',0)}L)</span>
                        </div>
                        {hist_cards}
                    </div>
                </div>

                <div class='bt-panel'>
                    <div style='font-size:14.5px; font-weight:900; color:#facc15; margin-bottom:10px; border-bottom:1px solid #334155; padding-bottom:6px;'>
                        📊 बैकटेस्ट रिपोर्ट (Pine Script Table Parity)
                    </div>
                    {bt_table_html}
                    <div class='item-card ic-ai' style='margin-top:12px;'>
                        <b>⚙️ एडवांस सेटिंग्स टिप:</b><br>
                        <span style='color:#cbd5e1;'>बाईं ओर ऊपर <b>&gt;</b> आइकन खोलकर आप <b>Auto/Manual Box, Divisor (10/15/20), ST Factor (3.0), Gaussian, KAMA ER, TP1/TP2/SL Bricks</b> और <b>AI Max Lot</b> लाइव बदल सकते हैं।</span>
                    </div>
                </div>
            </div>
        </div>
        """), unsafe_allow_html=True)

    else:
        err_msg = f" ({eng['last_err']})" if eng.get("last_err") else ""
        dashboard_slot.warning(f"⏳ V28.0 (AI-Renko Supertrend + KAMA [{eng['cfg']['timeframe']}]) डेटा लोड हो रहा है... कृपया 2 सेकंड प्रतीक्षा करें।{err_msg}")

    time.sleep(1.5)
