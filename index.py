from flask import Flask, request, jsonify
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
import binascii
import requests
import os
import time

# ============ secret.py ============
KEY = "Yg&tc%DEuh6%Zc^8"
IV = "6oyZDr22E3ychjM%"

app = Flask(__name__)

# قائمة الحسابات (uid, password)
ACCOUNTS = [
    ("4449511004", "ZIXRFWTWEDUD-CORTEX_TEAM"),
    ("4449511279", "ZIXNPMLJL2AP-CORTEX_TEAM"),
    ("4449511280", "ZIXQGOGT7TIS-CORTEX_TEAM"),
    ("4449511250", "ZIXWHJ4U3EMF-CORTEX_TEAM"),
    ("4449511338", "ZIXXZVMIWN9I-CORTEX_TEAM"),
    ("4449511308", "ZIXWUKQCRLUP-CORTEX_TEAM"),
    ("4449511252", "ZIXGEDMC3N9K-CORTEX_TEAM"),
    ("4449511490", "ZIXVMEJXGK37-CORTEX_TEAM"),
    ("4449511497", "ZIXWUZIFCQZ6-CORTEX_TEAM"),
    ("4449511580", "ZIXK2Z0IKZYB-CORTEX_TEAM"),
    ("4449511514", "ZIXOBZODAQGO-CORTEX_TEAM"),
    ("4449511617", "ZIXLULKNI6OH-CORTEX_TEAM"),
    ("4449511609", "ZIXKTHWWH872-CORTEX_TEAM"),
    ("4449511652", "ZIXAE5VMMGCE-CORTEX_TEAM"),
    ("4449511690", "ZIXH6FSYMNTQ-CORTEX_TEAM"),
    ("4449511693", "ZIX3AZQVUMXL-CORTEX_TEAM"),
    ("4449511728", "ZIX4KTBJCKUC-CORTEX_TEAM"),
    ("4449511684", "ZIXBIQ5PETMZ-CORTEX_TEAM"),
    ("4449511745", "ZIX2WS4AOL1R-CORTEX_TEAM"),
    ("4449514420", "ZIXJLK6TSE0N-CORTEX_TEAM"),
    ("4449514402", "ZIXIZ3C6UBOR-CORTEX_TEAM"),
    ("4449514499", "ZIXGMNKXKUSB-CORTEX_TEAM"),
    ("4449514416", "ZIXOVZBPV7Z0-CORTEX_TEAM"),
    ("4449514573", "ZIXO5D25RPWV-CORTEX_TEAM"),
    ("4449514655", "ZIXYBYQ3DCDC-CORTEX_TEAM"),
    ("4449514550", "ZIXNJOJPWK2X-CORTEX_TEAM"),
    ("4449514558", "ZIXZTFWPZWAG-CORTEX_TEAM"),
    ("4449514524", "ZIXOFDM3SJGY-CORTEX_TEAM"),
    ("4449515034", "ZIXQMYGZ9AR6-CORTEX_TEAM"),
    ("4449515275", "ZIXAB6D5I9ZK-CORTEX_TEAM"),
    ("4449515283", "ZIX1EJJACIKP-CORTEX_TEAM"),
    ("4449515375", "ZIXCWFR6QQB2-CORTEX_TEAM"),
    ("4449515955", "ZIXWHABCC8YT-CORTEX_TEAM"),
    ("4449516051", "ZIXWXYPX4PBL-CORTEX_TEAM"),
    ("4449516111", "ZIXWEKQQWVH7-CORTEX_TEAM"),
    ("4449515936", "ZIX7CU1QYFIV-CORTEX_TEAM"),
    ("4449516090", "ZIX0U94CIK89-CORTEX_TEAM"),
    ("4449516288", "ZIXGYXMBGHZV-CORTEX_TEAM"),
    ("4449515684", "ZIXVGSNUN1ID-CORTEX_TEAM"),
    ("4449516120", "ZIXGWHWQXS3X-CORTEX_TEAM"),
    ("4449515720", "ZIXZCIS21EGX-CORTEX_TEAM"),
    ("4449515889", "ZIX9M9VQE89T-CORTEX_TEAM"),
    ("4449515907", "ZIXYPFFL49MJ-CORTEX_TEAM"),
    ("4449516601", "ZIXARBTZ6J76-CORTEX_TEAM"),
    ("4449516614", "ZIXCVYWZXKLY-CORTEX_TEAM"),
    ("4449516488", "ZIXYKEONRB57-CORTEX_TEAM"),
    ("4449516868", "ZIXBWWFBT3C4-CORTEX_TEAM"),
    ("4449517051", "ZIXXAOMGKKLK-CORTEX_TEAM"),
    ("4449517117", "ZIXYGQ10CEMB-CORTEX_TEAM"),
    ("4449517717", "ZIXJ1ZQO9DCT-CORTEX_TEAM"),
    ("4449517963", "ZIXKSPL7AYGP-CORTEX_TEAM"),
    ("4449517274", "ZIXYYWO2RNQM-CORTEX_TEAM"),
    ("4449517668", "ZIX3SE8QMBL6-CORTEX_TEAM"),
    ("4449518221", "ZIXSA9OKAXX8-CORTEX_TEAM"),
    ("4449518229", "ZIXXUACOESTM-CORTEX_TEAM"),
    ("4449517666", "ZIXJZQRVUBUW-CORTEX_TEAM"),
    ("4449518190", "ZIXWYMX4Z097-CORTEX_TEAM"),
    ("4449517212", "ZIXVAR8MLYXC-CORTEX_TEAM"),
    ("4449517512", "ZIX3XBQHZXGE-CORTEX_TEAM"),
    ("4449518289", "ZIXZG5ZLCCSA-CORTEX_TEAM")
]

JWT_API = "https://masry-jwt-six.vercel.app/get?uid={}&password={}"

# تخزين بسيط للتوكنات (لن يعمل مع Vercel بشكل كامل لكن سنستخدمه مؤقتاً)
token_cache = {}

# ============ دوال استخراج التوكنات ============
def get_jwt_token(uid, password):
    """الحصول على JWT token من API"""
    cache_key = f"{uid}:{password}"
    
    # التحقق من الكاش
    if cache_key in token_cache:
        return token_cache[cache_key]
    
    try:
        url = JWT_API.format(uid, password)
        response = requests.get(url, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            # استخراج التوكن من الاستجابة
            if "token" in data:
                token = data["token"]
            elif "access_token" in data:
                token = data["access_token"]
            elif "garena_tokens" in data and "access_token" in data["garena_tokens"]:
                token = data["garena_tokens"]["access_token"]
            else:
                return None
            
            # تخزين في الكاش
            token_cache[cache_key] = token
            return token
    except:
        pass
    
    return None

def get_first_valid_token():
    """الحصول على أول توكن صالح"""
    for uid, password in ACCOUNTS:
        token = get_jwt_token(uid, password)
        if token:
            return token
    return None

# ============ دوال إنشاء البروتوباف ============
def create_uid_protobuf(uid):
    """إنشاء Protobuf يدوياً"""
    result = bytearray()
    
    # field 1 (saturn_)
    result.append(8)  # field 1, varint
    uid_int = int(uid)
    while uid_int > 127:
        result.append((uid_int & 127) | 128)
        uid_int >>= 7
    result.append(uid_int)
    
    # field 2 (garena)
    result.append(16)  # field 2, varint
    result.append(1)   # garena = 1
    
    return bytes(result)

def encrypt_aes(hex_data):
    """تشفير البيانات بـ AES"""
    try:
        cipher = AES.new(KEY.encode('utf-8')[:16], AES.MODE_CBC, IV.encode('utf-8')[:16])
        data_bytes = bytes.fromhex(hex_data)
        padded = pad(data_bytes, AES.block_size)
        encrypted = cipher.encrypt(padded)
        return binascii.hexlify(encrypted).decode()
    except:
        return None

# ============ دوال إرسال الزيارات ============
def send_single_visit(target_uid, jwt_token):
    """إرسال طلب زيارة واحد"""
    try:
        # إنشاء Protobuf
        protobuf_data = create_uid_protobuf(target_uid)
        hex_data = binascii.hexlify(protobuf_data).decode()
        
        # تشفير
        encrypted = encrypt_aes(hex_data)
        if not encrypted:
            return False
        
        # إرسال الطلب
        headers = {
            'User-Agent': 'Dalvik/2.1.0 (Linux; U; Android 9; SM-G975F)',
            'Connection': 'Keep-Alive',
            'Authorization': f'Bearer {jwt_token}',
            'X-Unity-Version': '2018.4.11f1',
            'X-GA': 'v1 1',
            'ReleaseVersion': 'OB52',
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        
        response = requests.post(
            'https://clientbp.ggblueshark.com/GetPlayerPersonalShow',
            headers=headers,
            data=bytes.fromhex(encrypted),
            timeout=5
        )
        
        # 200 = نجاح, 403 = محظور مؤقتاً (يعتبر نجاح)
        return response.status_code in [200, 403]
        
    except:
        return False

# ============ المسارات ============
@app.route('/')
def home():
    return jsonify({
        "status": "running",
        "message": "🔥 Free Fire Visit Sender",
        "developer": "@UXD_0",
        "team": "CTX",
        "accounts": len(ACCOUNTS),
        "endpoints": {
            "/visit?uid=<uid>": "Send 5 visits (sync)",
            "/quick_visit?uid=<uid>": "Send 1 visit",
            "/health": "Health check"
        }
    })

@app.route('/health')
def health():
    return jsonify({
        "status": "healthy",
        "accounts": len(ACCOUNTS),
        "time": time.time()
    })

@app.route("/visit", methods=["GET"])
def visit():
    """إرسال 5 زيارات (مناسب لـ Vercel)"""
    uid = request.args.get("uid", "")
    
    if not uid or not uid.isdigit():
        return jsonify({"error": "Invalid UID"}), 400
    
    # الحصول على توكن
    token = get_first_valid_token()
    if not token:
        return jsonify({"error": "No valid tokens"}), 503
    
    # إرسال 5 زيارات متتالية
    successful = 0
    for i in range(5):
        if send_single_visit(uid, token):
            successful += 1
        time.sleep(0.5)  # تأخير بسيط بين الزيارات
    
    return jsonify({
        "success": True,
        "uid": uid,
        "sent": successful,
        "total": 5
    })

@app.route("/quick_visit", methods=["GET"])
def quick_visit():
    """زيارة واحدة سريعة"""
    uid = request.args.get("uid", "")
    
    if not uid or not uid.isdigit():
        return jsonify({"error": "Invalid UID"}), 400
    
    # الحصول على توكن
    token = get_first_valid_token()
    if not token:
        return jsonify({"error": "No valid tokens"}), 503
    
    # إرسال الزيارة
    success = send_single_visit(uid, token)
    
    return jsonify({
        "success": success,
        "uid": uid,
        "message": "Visit sent" if success else "Failed"
    })

@app.route("/test", methods=["GET"])
def test():
    """اختبار الاتصال بالـ API"""
    token = get_first_valid_token()
    
    return jsonify({
        "token_available": token is not None,
        "accounts": len(ACCOUNTS),
        "cache_size": len(token_cache)
    })

# ============ Vercel handler ============
def handler(request, context):
    """Vercel serverless function handler"""
    with app.request_context(request.environ):
        try:
            response = app.full_dispatch_request()
            return response
        except Exception as e:
            return jsonify({
                "error": "Internal Server Error",
                "message": str(e)
            }), 500

# هذا مهم جداً لـ Vercel
app = handler