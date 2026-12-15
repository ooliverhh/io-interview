# io-interview

# ============================================================
# IMPORTS
# ============================================================

import json
import math
import os
import random
import re
import secrets
import sqlite3
import time
import urllib.request
import urllib.error
import base64
import hashlib
import hmac
import requests

from email.message import EmailMessage
from email.utils import formataddr
from email.policy import SMTP

from google.oauth2.credentials import Credentials

from google.auth.transport.requests import (
    AuthorizedSession,
)

from google.auth.exceptions import (
    RefreshError,
    TransportError,
)

from email_validator import (
    validate_email,
    EmailNotValidError,
)

from datetime import (
    date,
    datetime,
    timedelta,
    timezone,
)

from pathlib import Path

import stripe

from flask import (
    Flask,
    abort,
    g,
    redirect,
    render_template_string,
    request,
    session,
    send_file,
    send_from_directory,
    url_for,
    flash,
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash,
)


# ============================================================
# APPLICATION CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parent

DATA_DIR = Path(
    os.getenv(
        "DATA_DIR",
        str(ROOT)
    )
).resolve()

DATA_DIR.mkdir(
    parents=True,
    exist_ok=True
)

DB = Path(
    os.getenv(
        "DB_PATH",
        str(DATA_DIR / "shop.sqlite3")
    )
).resolve()

DB.parent.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# STORAGE DIRECTORIES
# ============================================================

AUDIO_DIR = DATA_DIR / "audio"

PROOF_DIR = DATA_DIR / "proofs"

QR_DIR = DATA_DIR / "qr"

VIDEO_DIR = DATA_DIR / "videos"

BACKUP_DIR = DATA_DIR / "backups"

EXTRA = ROOT / "extra_questions.json"

for directory in (
    AUDIO_DIR,
    PROOF_DIR,
    QR_DIR,
    VIDEO_DIR,
    BACKUP_DIR,
):

    directory.mkdir(
        parents=True,
        exist_ok=True
    )


# ============================================================
# WEBSITE SETTINGS
# ============================================================

BASE = os.getenv(
    "BASE_URL",
    "http://127.0.0.1:5000"
).strip().rstrip("/")

HK = timezone(
    timedelta(hours=8)
)

# HK$99.00
PRICE = 9900


# ============================================================
# ADMINISTRATOR CONFIGURATION
# ============================================================

ADMIN_USER = os.getenv(
    "ADMIN_USER",
    "admin"
).strip().casefold()

ADMIN_PASSWORD = os.getenv(
    "ADMIN_PASSWORD",
    ""
)


# ============================================================
# AI QUESTION GENERATION CONFIGURATION
# ============================================================

OPENAI_API_KEY = os.getenv(
    "OPENAI_API_KEY",
    ""
).strip()

OPENAI_MODEL = os.getenv(
    "OPENAI_MODEL",
    "gpt-4o-mini"
).strip()


# ============================================================
# STRIPE PAYMENT CONFIGURATION
# ============================================================

STRIPE_KEY = os.getenv(
    "STRIPE_SECRET_KEY",
    ""
).strip()

WEBHOOK_SECRET = os.getenv(
    "STRIPE_WEBHOOK_SECRET",
    ""
).strip()

STRIPE_ENABLED = bool(
    STRIPE_KEY and WEBHOOK_SECRET
)

stripe.api_key = STRIPE_KEY

LIVE = STRIPE_KEY.startswith(
    "sk_live_"
)

if LIVE and not BASE.startswith("https://"):

    raise RuntimeError(
        "Live Stripe payments require HTTPS BASE_URL."
    )


# ============================================================
# APPLICATION SECRET
# ============================================================

APP_SECRET = os.getenv(
    "APP_SECRET",
    ""
)

if len(APP_SECRET) < 32:

    raise RuntimeError(
        "APP_SECRET must contain at least 32 characters."
    )


# ============================================================
# FLASK APPLICATION
# ============================================================

app = Flask(
    __name__,
    static_folder=None
)

app.config.update(

    SECRET_KEY=APP_SECRET,

    SESSION_COOKIE_HTTPONLY=True,

    SESSION_COOKIE_SAMESITE="Lax",

    SESSION_COOKIE_SECURE=BASE.startswith(
        "https://"
    ),

    MAX_CONTENT_LENGTH=105 * 1024 * 1024,

)


# ============================================================
# FILE UPLOAD LIMITS
# ============================================================

# Maximum demonstration video: 100MB

VIDEO_LIMIT = 100 * 1024 * 1024

# Maximum audio and payment proof file: 15MB

FILE_LIMIT = 15 * 1024 * 1024


# ============================================================
# GOOGLE GMAIL API CONFIGURATION
# ============================================================

GOOGLE_CLIENT_ID = os.getenv(
    "GOOGLE_CLIENT_ID",
    ""
).strip()

GOOGLE_CLIENT_SECRET = os.getenv(
    "GOOGLE_CLIENT_SECRET",
    ""
).strip()

GOOGLE_REFRESH_TOKEN = os.getenv(
    "GOOGLE_REFRESH_TOKEN",
    ""
).strip()

GMAIL_SENDER = os.getenv(
    "GMAIL_SENDER",
    ""
).strip()


# ============================================================
# GMAIL API ENDPOINTS
# ============================================================

GMAIL_SCOPES = [
    "https://www.googleapis.com/auth/gmail.send"
]

GMAIL_TOKEN_URI = (
    "https://oauth2.googleapis.com/token"
)

GMAIL_SEND_ENDPOINT = (
    "https://gmail.googleapis.com/"
    "gmail/v1/users/me/messages/send"
)

GMAIL_TIMEOUT = 15

GMAIL_DISPLAY_NAME = "IO 面試練習室"


# ============================================================
# GMAIL CONFIGURATION VALIDATION
# ============================================================

EMAIL_CONFIG = {

    "GOOGLE_CLIENT_ID":
        GOOGLE_CLIENT_ID,

    "GOOGLE_CLIENT_SECRET":
        GOOGLE_CLIENT_SECRET,

    "GOOGLE_REFRESH_TOKEN":
        GOOGLE_REFRESH_TOKEN,

    "GMAIL_SENDER":
        GMAIL_SENDER,

}

MISSING_EMAIL_CONFIG = [

    name

    for name, value in EMAIL_CONFIG.items()

    if not value

]

EMAIL_ENABLED = not MISSING_EMAIL_CONFIG

GMAIL_SENDER_VALID = False

if GMAIL_SENDER:

    try:

        sender_result = validate_email(
            GMAIL_SENDER,
            check_deliverability=False,
            allow_smtputf8=False
        )

        GMAIL_SENDER = sender_result.normalized

        GMAIL_SENDER_VALID = True

    except EmailNotValidError:

        GMAIL_SENDER_VALID = False

        EMAIL_ENABLED = False


# ============================================================
# EMAIL VERIFICATION SETTINGS
# ============================================================

# Verification code expires after 10 minutes.

EMAIL_CODE_EXPIRY = 600

# Users must wait 60 seconds before requesting another code.

EMAIL_CODE_COOLDOWN = 60

# Maximum incorrect attempts for each verification code.

EMAIL_MAX_ATTEMPTS = 5

# Maximum requests per email address per hour.

EMAIL_HOURLY_LIMIT = 5

# Maximum requests across the website per hour.

EMAIL_GLOBAL_HOURLY_LIMIT = 100


# ============================================================
# EMAIL SERVICE STARTUP DIAGNOSTICS
# ============================================================

print(
    "=" * 60,
    flush=True
)

print(
    "[SYSTEM] IO Interview application starting.",
    flush=True
)

if EMAIL_ENABLED:

    print(
        "[EMAIL] Gmail configuration present.",
        flush=True
    )

    print(
        "[EMAIL] Automatic verification service enabled.",
        flush=True
    )

    print(
        "[EMAIL] Registration verification enabled.",
        flush=True
    )

    print(
        "[EMAIL] Password reset verification enabled.",
        flush=True
    )

    print(
        "[EMAIL] Existing account email linking enabled.",
        flush=True
    )

    print(
        "[EMAIL] Gmail authorization will be checked "
        "during email submission.",
        flush=True
    )

else:

    print(
        "[EMAIL ERROR] Gmail service is disabled.",
        flush=True
    )

    if MISSING_EMAIL_CONFIG:

        print(
            "[EMAIL ERROR] Missing environment variables: "
            + ", ".join(MISSING_EMAIL_CONFIG),
            flush=True
        )

    if GMAIL_SENDER and not GMAIL_SENDER_VALID:

        print(
            "[EMAIL ERROR] GMAIL_SENDER format is invalid.",
            flush=True
        )

print(
    f"[EMAIL] Verification expiry: "
    f"{EMAIL_CODE_EXPIRY // 60} minutes.",
    flush=True
)

print(
    f"[EMAIL] Request cooldown: "
    f"{EMAIL_CODE_COOLDOWN} seconds.",
    flush=True
)

print(
    "=" * 60,
    flush=True
)


# ============================================================
# INTERVIEW PLAN
# ============================================================

PLAN = [

    (
        "intro",
        "自我介紹",
        1,
        180
    ),

    (
        "personal",
        "個人題",
        2,
        120
    ),

    (
        "situation",
        "情景題",
        2,
        240
    ),

    (
        "news",
        "時事題",
        1,
        240
    ),

    (
        "department",
        "部門題",
        2,
        180
    ),

    (
        "national",
        "國情題",
        1,
        180
    ),

]


# ============================================================
# INTERVIEW TOTAL TIME
# ============================================================

TOTAL = sum(

    count * seconds

    for _, _, count, seconds in PLAN

)


# ============================================================
# TOTAL NUMBER OF QUESTIONS
# ============================================================

QUESTION_COUNT = sum(

    count

    for _, _, count, _ in PLAN

)


# ============================================================
# INTERVIEW SECTION NAMES
# ============================================================

SECTIONS = {

    key: label

    for key, label, _, _ in PLAN

}

# ============================================================
# DATABASE
# ============================================================

def db():
    if "db" not in g:
        g.db = sqlite3.connect(
            DB,
            timeout=30
        )

        g.db.row_factory = sqlite3.Row

        g.db.execute(
            "PRAGMA foreign_keys=ON"
        )

        g.db.execute(
            "PRAGMA busy_timeout=30000"
        )

    return g.db


# ============================================================
# CLOSE DATABASE CONNECTION
# ============================================================

@app.teardown_appcontext
def close_db(error=None):
    connection = g.pop("db", None)

    if connection is not None:
        connection.close()


# ============================================================
# FETCH ONE DATABASE RECORD
# ============================================================

def one(sql, args=()):
    return db().execute(
        sql,
        args
    ).fetchone()


# ============================================================
# FETCH MULTIPLE DATABASE RECORDS
# ============================================================

def all_rows(sql, args=()):
    return db().execute(
        sql,
        args
    ).fetchall()


# ============================================================
# GET WEBSITE SETTINGS
# ============================================================

def setting(key, default=""):
    row = one(
        """
        SELECT value
        FROM settings
        WHERE key=?
        """,
        (key,)
    )

    return row["value"] if row else default


# ============================================================
# SAVE WEBSITE SETTINGS
# ============================================================

def save_setting(key, value):
    db().execute(
        """
        INSERT INTO settings(key,value)
        VALUES (?,?)
        ON CONFLICT(key)
        DO UPDATE SET value=excluded.value
        """,
        (key, str(value))
    )


# ============================================================
# JSON ENCODING
# ============================================================

def encode(value):
    return json.dumps(
        value,
        ensure_ascii=False
    )


# ============================================================
# PARSE FOLLOW-UP QUESTIONS
# ============================================================

def parse_follow(raw):
    if isinstance(raw, list):
        return [
            str(x).strip()
            for x in raw
            if str(x).strip()
        ]

    if not raw:
        return []

    try:
        parsed = json.loads(raw)

        if isinstance(parsed, list):
            return [
                str(x).strip()
                for x in parsed
                if str(x).strip()
            ]

    except (ValueError, TypeError):
        pass

    return [
        line.strip()
        for line in str(raw).splitlines()
        if line.strip()
    ]


# ============================================================
# QUESTION BANK
# ============================================================

def card(
    section,
    question,
    answer,
    follow=None,
    published="",
    source="",
    framework=""
):
    return dict(
        section=section,
        question=question,
        answer=answer,
        follow=list(follow or []),
        published=published,
        source=source,
        framework=framework
    )

# ---------- Question bank ----------

def card(section, question, answer, follow=None, published="", source="", framework=""):
    return dict(section=section, question=question, answer=answer,
                follow=list(follow or []), published=published,
                source=source, framework=framework)


BANK = [
    # ============ intro ============
    card("intro", "用廣東話介紹自己。揀一段經歷，講清楚點解你想做入境事務主任。",
         "長官，我叫［姓名］，現時［工作／讀書背景］，喺過去幾年累積咗一啲同「核實資料、向人解釋決定」"
         "相關嘅經驗，令我確立投考入境事務主任嘅志願。\n\n"
         "長官，我記得有一次［具體困難］，當時我負責［你嘅責任］。我先［核實嘅步驟］，"
         "再［採取嘅行動］，結果［真實結果］。呢次經歷令我發現，我唔單止享受查根究底嘅過程，"
         "更享受喺壓力下用清楚嘅語言向對方解釋判斷嘅依據。\n\n"
         "長官，我認為入境事務主任正正係一份「既要核實、又要解釋、亦要帶隊」嘅工作——"
         "由口岸查驗、簽證審批到調查行動，每一環都要求同事既專業又同理心。"
         "我希望將呢個長處帶入部門，並喺實際工作同持續培訓中，學習成為一位可以帶領團隊、"
         "同時守住程序同原則嘅主任。",
         ["如果只得最後三十秒，你最想考官記得邊一點？",
          "呢段經歷入面，邊部分係你獨立決定？",
          "如果再有一次，你會點樣做得更好？"],
         framework="【四段式：背景 → 事件 → 發現 → 動機】\n1. 背景：姓名、現況（一句）\n2. 事件：一次具體困難，你負責咩，採取咗咩行動，結果點\n3. 發現：呢次經歷令你發現自己邊項特質適合呢份工\n4. 動機：連繫入境處嘅角色（核實 / 解釋 / 帶隊）\n提示：唔好只講「我鍾意幫人」，要講你點樣「核實」同「解釋」。"),

    card("intro", "Introduce yourself in English. Tell us about a decision you took responsibility for.",
         "Sir/Madam, my name is [name]. In my [role], I was responsible for [task]. "
         "When [problem] arose, I first checked [fact], then decided to [action], and the outcome was [outcome].\n\n"
         "Sir/Madam, what made that decision meaningful to me was not only the result, but the fact that "
         "I had to weigh speed against accuracy. I documented my reasoning, informed the relevant "
         "stakeholders, and accepted responsibility for the outcome.\n\n"
         "Sir/Madam, that experience is one reason I want to join the Immigration Department: "
         "the role combines factual judgment with public service.",
         ["What part of that decision was yours rather than the team's?",
          "What would you have done if your first choice had failed?",
          "How did you know your decision was the right one?"],
         framework="【四段式：Who → What → Why it matters → Why ImmD】\n1. Name + role\n2. One decision: checked X → decided Y → outcome Z\n3. Reflection: weigh speed vs accuracy\n4. Connect to the role: factual judgment + public service"),

    card("intro", "請用普通話介紹自己，重點說明一次你協助別人解決問題的經歷。",
         "長官，我叫［姓名］，目前［工作／讀書背景］。我想分享一次協助別人解決問題的經歷。\n\n"
         "長官，當時有一位［服務對象］遇到［具體問題］。我先確認咗［關鍵事實］，"
         "再以［行動］協助佢，最後［結果］。呢次經歷讓我明白，"
         "要令對方真正明白，唔單止要「做對程序」，仲要「講清楚下一步」。\n\n"
         "長官，我認為入境處每日面對大量查詢同申請，"
         "同事既要按程序辦事，又要用對方聽得明嘅語言解釋。",
         ["如果對方不同意你的建議，你會怎樣回應？",
          "你點知道對方真係明白你嘅解釋？",
          "呢次經歷對你日後服務市民有咩啟發？"],
         framework="【四段式：背景 → 事件 → 發現 → 連繫工作】\n1. 姓名 + 現況\n2. 服務對象、問題、行動、結果\n3. 「程序對」同「講得明」同樣重要\n4. 連繫入境處：每日處理查詢同申請"),

    card("intro", "點解你選擇投考入境事務主任，而唔係其他紀律部隊？",
         "長官，我喺投考前認真了解過幾個紀律部隊嘅工作重點，最後選擇入境事務處，"
         "係因為佢嘅工作範圍同市民接觸面最廣。\n\n"
         "長官，據我理解，入境處嘅工作既包括口岸出入境查驗，亦涵蓋簽證審批、"
         "身份證同特區護照簽發、出生登記，以至調查非法勞工、處理免遣返聲請等執法工作。"
         "呢種「服務 + 執法 + 國際聯繫」嘅組合，喺其他紀律部隊相對少見。\n\n"
         "長官，我過去嘅［具體經驗］令我發現自己喜歡喺前線同時處理「核實資料」同「向人解釋決定」嘅工作。",
         ["你對入境處邊一項工作最有興趣？點解？",
          "如果獲派去一個你唔熟悉嘅崗位，你會點準備？",
          "你對「紀律」同「服務」嘅平衡有咩睇法？"],
         framework="【四段式：比較 → 事實 → 個人經驗 → 結論】\n1. 比較過邊幾個部隊（唔好貶低其他部隊）\n2. 入境處工作範圍廣\n3. 個人經驗：核實 + 解釋\n4. 結論：入境處最能發揮"),

    card("intro", "你覺得自己最大嘅優點同缺點係咩？請各舉一個例子。",
         "長官，我最大嘅優點係「核對習慣」——我做任何資料處理都會核對兩次。\n\n"
         "長官，我嘅缺點係以前唔太敢打斷人，導致有時喺會議上錯過確認重點嘅機會。"
         "後來我學會用禮貌方式講：「唔好意思，我想確認一下你意思係咪……」，"
         "結果溝通反而更順暢。",
         ["你嘅缺點喺壓力下會唔會更明顯？",
          "同事會點形容你？",
          "你最近一次收到嘅批評係咩？"],
         framework="【四段式：優點 + 例子 → 缺點 + 例子 → 反思 → 承諾】\n1. 優點：同工作相關\n2. 缺點：真實但唔致命\n3. 反思：缺點唔需要掩飾\n4. 承諾：會繼續提醒自己"),

    card("intro", "你點樣理解入境事務主任嘅角色？",
         "長官，我理解入境事務主任嘅角色係「三重身份」：政策執行者、前線領導者、部門代表。\n\n"
         "長官，作為政策執行者，主任要確保出入境政策同程序喺前線準確落實；"
         "作為前線領導者，主任要帶領團隊、分配工作、處理突發事件；"
         "作為部門代表，主任要喺市民同旅客面前清晰解釋決定。",
         ["你覺得最難處理嘅係邊一方面？",
          "如果你嘅決定被市民質疑，你會點解釋？",
          "你覺得主任最需要嘅領導特質係咩？"],
         framework="【三層角色框架】\n1. 政策執行者\n2. 前線領導者\n3. 部門代表\n結尾：三者缺一不可"),

    card("intro", "過去一年，你為投考呢個職位做過咩準備？",
         "長官，過去一年我從三方面準備：知識、技能、心態。\n\n"
         "長官，知識方面，我閱讀咗入境處年報、新聞公報同施政報告，"
         "並持續留意部門近期動態，例如 Skytrax 2025 獲獎、皇崗口岸合作查驗、"
         "「Go香港」應用程式同人才入境計劃。\n\n"
         "技能方面，我練習咗用廣東話、英文同普通話介紹自己。",
         ["你覺得自己仲有邊方面未準備好？",
          "你點樣確定自己適合呢份工？",
          "如果今次唔成功，你下一步會點？"],
         framework="【三方面框架】\n1. 知識：年報、新聞、施政報告\n2. 技能：語言、模擬面試\n3. 心態：明白政策背後原因"),

    card("intro", "你點樣喺壓力下保持表現？舉一個真實例子。",
         "長官，我認為壓力下保持表現嘅關鍵係「先穩定自己，再處理問題」。\n\n"
         "長官，我記得有一次［具體壓力情境］，當時我提醒自己先深呼吸，"
         "並列出最需要處理嘅三項，再逐項完成。結果［真實結果］。",
         ["如果壓力持續幾個星期，你會點處理？",
          "你有冇試過壓力影響表現？後來點改善？",
          "你會點支援一位壓力好大嘅同事？"],
         framework="【四段式：壓力來源 → 即時反應 → 方法 → 反思】\n1. 壓力來源要具體\n2. 先穩定再處理\n3. 分優先、求助、事後檢視\n4. 連繫入境處工作"),

    card("intro", "你覺得自己嘅溝通能力適合做前線工作嗎？舉例說明。",
         "長官，我認為自己嘅溝通能力適合做前線工作，因為我習慣「先確認對方需要，再解釋下一步」。\n\n"
         "長官，我記得有一次［具體例子］，我用簡單詞語同具體例子解釋，"
         "並請對方用自己嘅說話講返一次，確保佢明白。",
         ["如果對方情緒激動，你會點調整？",
          "你點確認對方真係明白？",
          "你有冇試過解釋完之後對方仍然誤解？點補救？"],
         framework="【四段式：立場 → 例子 → 方法 → 反思】\n1. 立場：適合，習慣先確認需要\n2. 例子：具體溝通經歷\n3. 方法：確認理解、情緒處理、傳譯\n4. 反思：講清楚 + 聽得明"),

    card("intro", "你對「服務市民」同「執行政策」之間嘅張力有咩睇法？",
         "長官，我認為「服務市民」同「執行政策」唔一定對立，關鍵係「透明同一致」。\n\n"
         "長官，政策背後通常有公共利益考慮。前線同事如果清楚解釋政策原因，"
         "市民即使唔完全同意，亦較容易接受。",
         ["如果市民嘅情況好特殊，你會點做？",
          "你會點向上司反映政策上嘅困難？",
          "你覺得前線同事最需要咩支援？"],
         framework="【三層框架】\n1. 立場：唔一定對立\n2. 分析：政策有公共利益\n3. 平衡：程序一致 + 解釋清楚 + 態度尊重"),

    # ============ personal ============
    card("personal", "講一次你收到唔容易接受、但最後幫到你嘅意見。",
         "長官，我記得有一次［具體情境］，有人指出我［具體行為］有問題，"
         "當時我唔太接受。事後我冷靜落嚟，問自己：「如果對方講嘅有一半係真，我可以點改？」"
         "我嘗試［你嘅改法］，並喺下一次［具體情況］中觀察效果，結果［真實結果］。",
         ["你點知道自己真係有進步？",
          "如果對方語氣唔好，你仲會唔會接受？",
          "你最近一次主動尋求意見係幾時？"],
         framework="【四段式：情境 → 反應 → 改法 → 反思】\n1. 情境：邊個、幾時、指出咩\n2. 反應：你當時唔接受\n3. 改法：你試咗咩、效果如何\n4. 反思：意見唔易接受，用行動證明"),

    card("personal", "如果輪班影響你原有嘅生活安排，你有咩實際準備？",
         "長官，我明白輪班係紀律部隊工作嘅一部分，我唔會話「完全冇問題」，"
         "但我已經做咗具體準備。\n\n"
         "長官，我預計最大挑戰係［實際限制］。我已經［做過嘅準備］。"
         "如果臨時有變，我會［可行安排］。",
         ["有邊一項安排你仲未落實？",
          "你嘅家人對輪班有咩睇法？",
          "如果連續幾晚夜班，你會點保持狀態？"],
         framework="【四段式：承認挑戰 → 具體準備 → 應變 → 誠實】\n1. 唔會話「完全冇問題」\n2. 列出已做嘅具體安排\n3. 如果臨時有變\n4. 未試過就如實講"),

    card("personal", "講一次你要帶領比自己更有經驗嘅隊員完成工作嘅經歷。",
         "長官，我記得有一次［具體情境］，我要帶領幾位比我更有經驗嘅隊員完成［任務］。\n\n"
         "長官，我嘅做法係：第一，先聽隊員意見；第二，清楚講明我負責嘅結果同時間表；"
         "第三，喺關鍵決定上，我會問「如果咁做，最壞情況係咩？」再作判斷。",
         ["如果隊友當時反對，你會改變邊一步？",
          "你點建立隊員對你嘅信任？",
          "如果隊員表現未如理想，你會點處理？"],
         framework="【四段式：情境 → 做法 → 結果 → 反思】\n1. 任務、隊員背景、你嘅責任\n2. 先聽 → 講明責任 → 問最壞情況\n3. 結果要具體\n4. 領導 = 整合資訊 + 承擔結果"),

    card("personal", "有冇一次你發現自己交咗有錯嘅資料？你第一時間做咗咩？",
         "長官，我記得有一次我提交咗一份［文件／資料］，後來發現［具體錯誤］。"
         "我第一時間做嘅事，係核實錯處範圍，再通知所有受影響嘅人。\n\n"
         "長官，我嘅步驟係：停止使用 → 通知 → 提出修正 → 加設覆核。",
         ["如果冇人發現個錯，你仲會唔會主動講？點解？",
          "你點確保同類錯誤唔會再發生？",
          "如果錯誤影響到市民，你會點補救？"],
         framework="【四段式：錯誤 → 步驟 → 反思 → 連繫工作】\n1. 咩錯、幾時發現\n2. 停止 → 通知 → 修正 → 防重犯\n3. 錯誤不可怕，隱瞞才可怕\n4. 入境處處理大量個人資料"),

    card("personal", "講一次你同同事有分歧，最後點解決。",
         "長官，我記得有一次［具體情境］，我同一位同事喺［分歧內容］上有唔同意見。\n\n"
         "長官，我嘅做法係：先聽對方完整講一次，唔打斷；重複對方論點，確認理解；"
         "提出「我哋共同目標係咩？」將討論由立場拉回目標；如果仍然有分歧，就請示上司。",
         ["如果最後用咗對方方案但失敗，你會點？",
          "你點確保分歧唔影響工作氣氛？",
          "你有冇試過要向上司尋求裁決？"],
         framework="【四段式：分歧 → 做法 → 結果 → 反思】\n1. 內容、雙方立場\n2. 先聽 → 重複確認 → 拉回目標 → 請示\n3. 結果要具體\n4. 對事不對人"),

    card("personal", "你點樣安排優先次序？舉一個工作或學業例子。",
         "長官，我嘅優先次序原則係「先分辨緊急同重要，再考慮影響範圍」。\n\n"
         "長官，我記得有一次［具體情境］，我先列出每項任務嘅截止時間同影響範圍，"
         "再同相關人確認邊項可以延後。",
         ["如果所有事都緊急，你會點揀？",
          "你有冇試過估錯優先次序？後來點修正？",
          "你點同上司交代進度？"],
         framework="【四段式：原則 → 例子 → 方法 → 反思】\n1. 緊急 vs 重要 + 影響範圍\n2. 多項任務並行\n3. 請示、交代進度\n4. 連繫前線工作"),

    card("personal", "講一次你主動做咗超出職責範圍嘅事。",
         "長官，我記得有一次［具體情境］，我見到［具體問題］，"
         "雖然唔係我嘅職責，但我決定主動處理。\n\n"
         "長官，我嘅做法係：確認權限 → 通知相關人 → 完成後報告。",
         ["如果上司唔認同你咁做，你會點？",
          "你點拿捏主動同越權之間嘅界線？",
          "呢件事之後，你有冇改變做法？"],
         framework="【四段式：情境 → 做法 → 結果 → 反思】\n1. 問題、唔係你職責\n2. 確認權限 → 通知 → 完成後報告\n3. 結果要具體\n4. 主動同越權嘅界線係「透明」"),

    card("personal", "你最近學咗咩新技能？點樣學？",
         "長官，我最近學咗［具體技能］。我嘅學習方法係「目標 + 練習 + 反饋」。\n\n"
         "長官，我先設定具體目標，然後每日練習，再請［對象］給我反饋。",
         ["你點衡量自己學到幾多？",
          "你會唔會教返同事？",
          "如果學習資源有限，你會點做？"],
         framework="【四段式：技能 → 方法 → 困難 → 反思】\n1. 具體講學咗咩\n2. 目標 + 練習 + 反饋\n3. 你遇到咩、點克服\n4. 持續學習 = 適應力"),

    card("personal", "講一次你喺團隊入面擔當協調角色嘅經歷。",
         "長官，我記得有一次［具體情境］，團隊成員背景差異好大，我擔當協調角色。\n\n"
         "長官，我嘅做法係：了解每位成員嘅強項同限制；清楚分工；定期跟進。",
         ["如果團隊成員唔合作，你會點？",
          "你點確保所有人都有貢獻？",
          "你學到咩關於團隊協作嘅事？"],
         framework="【四段式：情境 → 做法 → 結果 → 反思】\n1. 成員背景、團隊目標\n2. 了解強項 → 清楚分工 → 定期跟進\n3. 結果要具體\n4. 協調 = 令每位成員覺得有貢獻"),

    card("personal", "你點處理失敗？舉一個例子。",
         "長官，我記得有一次［具體失敗］，事後我冷靜分析，發現失敗原因包括［原因一］同［原因二］。\n\n"
         "長官，我嘅處理步驟係：承認失敗 → 分析原因 → 提出改善 → 付諸行動。",
         ["你點面對其他人嘅失望？",
          "如果失敗係因為外力，你會點？",
          "你有冇試過同一件事失敗兩次？"],
         framework="【四段式：失敗 → 分析 → 處理 → 反思】\n1. 具體講咩事\n2. 原因（自己 vs 外力）\n3. 承認 → 分析 → 改善 → 行動\n4. 失敗不可怕，唔知點解失敗才可怕"),

    card("personal", "講一次你要喺短時間內學識新工作流程嘅經歷。",
         "長官，我記得有一次［具體情境］，我要喺［時間］內掌握一套新流程。\n\n"
         "長官，我嘅做法係：先分辨關鍵步驟；主動向［對象］請教；自己試做；寫下筆記。",
         ["你點知道自己真係掌握咗？",
          "如果流程中途改變，你會點應對？",
          "你會點記錄所學，方便日後參考？"],
         framework="【四段式：情境 → 做法 → 結果 → 反思】\n1. 時間壓力、新流程\n2. 分主次 → 請教 → 示範 → 試做 → 筆記\n3. 結果要具體\n4. 快速學習 = 主次 + 請教 + 反饋"),

    card("personal", "你點樣面對沉悶或重複嘅工作？",
         "長官，我唔會話自己「完全唔覺得悶」，但我會用三個方法保持專注同質素。\n\n"
         "長官，第一，設定小目標；第二，定期檢查準確度；第三，提醒自己重複工作嘅價值在於「穩定」。",
         ["如果重複工作出錯，你會點處理？",
          "你覺得重複工作有咩價值？",
          "你會點鼓勵同事保持士氣？"],
         framework="【三段式：承認 → 方法 → 價值】\n1. 唔會話完全唔悶\n2. 小目標、檢查準確度\n3. 重複工作 = 穩定"),

    card("personal", "講一次你要向唔熟悉嘅人解釋複雜資訊嘅經歷。",
         "長官，我記得有一次［具體情境］，我需要向一位［對象］解釋［複雜資訊］。\n\n"
         "長官，我嘅做法係：了解對方想知咩；避免術語；請對方講返一次；提供書面摘要。",
         ["如果對方唔明白，你會點再解釋？",
          "你點避免用太多術語？",
          "你會唔會用例子？點揀例子？"],
         framework="【四段式：情境 → 做法 → 結果 → 反思】\n1. 對象、複雜資訊、背景差異\n2. 了解需要 → 避免術語 → 確認理解\n3. 結果要具體\n4. 以對方為中心"),

    card("personal", "你點平衡工作同個人生活？",
         "長官，我唔會話自己「平衡得完美」，但我有具體安排。\n\n"
         "長官，我嘅做法係：固定作息；預留運動或家人時間；同家人溝通工作安排；工作增加時調整優先次序。",
         ["如果工作突然增加，你會點調整？",
          "你點知道自己需要休息？",
          "你會點支援一位工作過勞嘅同事？"],
         framework="【四段式：承認 → 安排 → 應變 → 支援】\n1. 唔會話平衡得完美\n2. 作息、運動、家人\n3. 工作增加時點調整\n4. 留意同事狀態"),

    card("personal", "講一次你發現同事做錯事，你點處理。",
         "長官，我記得有一次［具體情境］，我發現一位同事［具體錯誤］。\n\n"
         "長官，我嘅做法係：私下核實事實；私下溝通；輕微就提醒，嚴重就上報。",
         ["如果同事否認，你會點？",
          "你點避免令同事覺得被針對？",
          "如果錯誤影響市民，你會點補救？"],
         framework="【四段式：情境 → 做法 → 結果 → 反思】\n1. 發現咩錯誤\n2. 核實 → 私下溝通 → 輕微提醒 / 嚴重上報\n3. 結果要具體\n4. 對事不對人"),

    card("personal", "你點理解「誠信」？舉例說明你點實踐。",
         "長官，我理解「誠信」係指「唔隱瞞、唔濫用、一致」。\n\n"
         "長官，唔隱瞞即係犯錯要主動講；唔濫用即係唔利用職權；"
         "一致即係對所有人用同一標準。",
         ["如果誠信同效率有衝突，你會點揀？",
          "你點處理同事嘅不誠實行為？",
          "你覺得誠信可以點樣培訓？"],
         framework="【三段式：定義 → 例子 → 重要性】\n1. 唔隱瞞 + 唔濫用 + 一致\n2. 一次具體實踐\n3. 紀律部隊基礎"),

    card("personal", "講一次你主動承認錯誤嘅經歷。",
         "長官，我記得有一次［具體錯誤］，當時我可以選擇唔講，但我決定主動承認。\n\n"
         "長官，我嘅做法係：核實錯誤範圍；通知受影響嘅人；提出修正方案；加設預防措施。",
         ["如果承認錯誤會令你受罰，你仲會唔會講？",
          "你點鼓勵團隊成員坦白？",
          "呢件事對你嘅影響係咩？"],
         framework="【四段式：錯誤 → 步驟 → 結果 → 反思】\n1. 具體講\n2. 核實 → 通知 → 修正 → 預防\n3. 結果要具體\n4. 越早承認，影響越細"),

    card("personal", "你點應對規則唔清晰嘅情況？",
         "長官，我有一套步驟：收集資訊，睇下有冇指引；向上司請示；記錄決定同理由；事後檢視。",
         ["如果時間唔容許請示，你會點？",
          "你點確保自己嘅決定可以解釋？",
          "你會點處理事後嘅質疑？"],
         framework="【四段式：情境 → 步驟 → 原則 → 反思】\n1. 規則唔清晰\n2. 收集資訊 → 請示 → 記錄 → 檢視\n3. 原則：透明\n4. 請示意識 + 記錄習慣"),

    card("personal", "講一次你幫助新同事適應工作嘅經歷。",
         "長官，我記得有一次［具體情境］，一位新同事［具體困難］。\n\n"
         "長官，我嘅做法係：了解對方困難；示範一次；讓對方試做；定期跟進。",
         ["如果新同事學得慢，你會點？",
          "你點平衡自己工作同支援他人？",
          "你覺得新人最需要咩支援？"],
         framework="【四段式：情境 → 做法 → 結果 → 反思】\n1. 新同事嘅困難\n2. 了解 → 示範 → 指導 → 跟進\n3. 結果要具體\n4. 幫助唔在於代做"),

    card("personal", "你點看待「問問題」？你係咪一個願意提問嘅人？",
         "長官，我認為「問問題」係負責任嘅表現，但要有準備。\n\n"
         "長官，我嘅做法係：先自己查資料；整理好問題；問完之後記錄答案。",
         ["如果問題顯得好基本，你會唔會問？",
          "你點確保問題問得精準？",
          "你點鼓勵同事提問？"],
         framework="【三段式：立場 → 做法 → 反思】\n1. 問問題係負責任\n2. 先查 → 整理 → 記錄\n3. 唔好怕基本"),

    # ============ situation ============
    card("situation", "依家要去餐廳捉非法勞工，你當我係你嘅隊員，同我brief一次。",
         "長官，明白。以下係行動簡報：\n\n"
         "第一，目標同背景：我哋今日嘅目標係［餐廳位置］，情報顯示有［目標人物特徵］涉嫌從事［工種］。\n\n"
         "第二，分工：［隊員 A］負責截停；［隊員 B］負責蒐證；［隊員 C］負責把守後門；我負責現場指揮。\n\n"
         "第三，拘捕後程序：核實身份 → 通知支援 → 帶回。\n\n"
         "第四，安全注意事項：避免衝突、注意廚房利器、留意同黨。",
         ["如果目標人物突然從後門逃走，邊個負責追？",
          "如果餐廳負責人拒絕合作，你會點指令隊員處理？",
          "如果有顧客在場拍攝，你點指示隊員應對？"],
         framework="【五段簡報框架】\n1. 目標同背景\n2. 環境評估\n3. 分工\n4. 拘捕後程序\n5. 安全注意事項"),

    card("situation", "兩位同事喺櫃位前爭論交接安排，等候嘅市民收到兩個唔同指示。你會先處理咩？",
         "長官，我會先處理市民，再處理同事。\n\n"
         "長官，第一步，即時向市民提供經核實嘅指示；第二步，分開兩位同事，核對交接紀錄；"
         "第三步，訂明由邊位確認交接。",
         ["如果其中一位係資深同事，做法有冇唔同？",
          "你點避免同類事情再發生？",
          "如果市民已經投訴，你會點處理？"],
         framework="【三步框架】\n1. 先處理市民\n2. 再處理同事\n3. 根治問題"),

    card("situation", "自助服務站暫停運作，一位市民話已經輸入咗申請資料。你點答先唔會令佢重複申請？",
         "長官，我唔會假設份申請已經提交，亦唔會叫市民即刻再交。\n\n"
         "長官，我嘅做法係：問確認訊息；按獲授權方法核實；如果查唔到就解釋跟進；提醒保留紀錄。",
         ["如果佢急住走，你可以即場俾佢咩有用資料？",
          "你點同技術支援交代問題？",
          "如果系統好快恢復，你會點通知市民？"],
         framework="【四步框架】\n1. 唔假設\n2. 核實\n3. 跟進\n4. 保護私隱"),

    card("situation", "一位舊同學私訊你，叫你幫手睇吓佢配偶份申請排到邊。你會點覆？",
         "長官，我會直接拒絕，但會清楚解釋原因同提供正式途徑。\n\n"
         "長官，我會咁覆：「我唔可以因為私人關係查個案，但可以話你知正式查詢途徑。」",
         ["如果你只查進度、唔改資料，問題喺邊？",
          "你點向舊同學解釋而唔傷感情？",
          "如果對方持續要求，你會點？"],
         framework="【三步框架】\n1. 拒絕\n2. 解釋\n3. 轉介"),

    card("situation", "旅客似乎聽唔明你嘅解釋，但一路點頭。你會點確認佢明白？",
         "長官，我唔會將點頭當作理解或同意。\n\n"
         "長官，我嘅做法係：問旅客想用邊種語言；用清楚短句解釋；請旅客講返下一步；如需要就安排傳譯。",
         ["等傳譯期間，你點向旅客交代進度？",
          "如果冇傳譯可用，你會點做？",
          "你點記錄你已經解釋清楚？"],
         framework="【四步框架】\n1. 唔假設\n2. 問語言\n3. 請對方講返\n4. 安排傳譯"),

    card("situation", "一位市民大聲投訴等候時間太長，其他市民開始鼓譟。你會點處理？",
         "長官，我會分三步：穩定情緒、維持秩序、檢視流程。\n\n"
         "長官，第一步，保持冷靜，簡短承認感受；第二步，請同事協助維持秩序；第三步，事後檢視流程。",
         ["如果對方要求見上司，你會點？",
          "你點平衡投訴人同其他市民嘅需要？",
          "事後你會點記錄同跟進？"],
         framework="【三步框架】\n1. 穩定情緒\n2. 維持秩序\n3. 檢視流程"),

    card("situation", "你發現同事將一份含個人資料嘅文件放喺當眼位置。你會點做？",
         "長官，我會即時處理，再私下提醒。\n\n"
         "長官，第一步，將文件遮蓋或移去安全位置；第二步，私下通知同事；第三步，嚴重或重複就上報。",
         ["如果同事唔覺得有問題，你會點？",
          "你點確保自己唔會犯同類錯誤？",
          "你覺得部門可以點改善？"],
         framework="【三步框架】\n1. 即時：遮蓋文件\n2. 私下：提醒同事\n3. 上報：嚴重或重複"),

    card("situation", "一位申請人嘅文件唔齊全，但佢話已經問過同事可以後補。你會點處理？",
         "長官，我會先核實，再清楚解釋，最後記錄。\n\n"
         "長官，第一步，核實申請人所講嘅安排；第二步，如果冇紀錄就解釋要求；第三步，記錄情況。",
         ["如果佢情緒激動，你會點？",
          "你點避免同同事講法唔一致？",
          "如果確實係同事講錯，你會點跟進？"],
         framework="【三步框架】\n1. 核實\n2. 解釋\n3. 記錄"),

    card("situation", "你喺口岸遇到一位旅客證件即將到期，佢好緊張。你會點處理？",
         "長官，我會先確認，再解釋，最後轉介。\n\n"
         "長官，第一步，確認旅客證件狀態；第二步，清楚講解可行選項；第三步，提醒盡快處理。",
         ["如果佢要求通融，你會點回應？",
          "你點確保佢明白後續步驟？",
          "如果涉及其他部門，你會點轉介？"],
         framework="【三步框架】\n1. 確認\n2. 解釋\n3. 轉介"),

    card("situation", "你發現自己俾市民嘅指示可能講錯咗。你會點做？",
         "長官，我會即時更正，並向上司報告。\n\n"
         "長官，第一步，核實正確指示；第二步，盡快聯絡市民更正；第三步，向上司報告；第四步，記錄避免同事重複。",
         ["如果市民已經離開，你會點？",
          "你點向市民解釋錯誤？",
          "你點防止同類錯誤？"],
         framework="【四步框架】\n1. 核實\n2. 更正\n3. 報告\n4. 記錄"),

    card("situation", "兩位市民同時聲稱自己先排隊，現場冇清晰紀錄。你會點處理？",
         "長官，我會先分開兩人，再按現場情況安排。\n\n"
         "長官，第一步，分開兩位市民；第二步，根據情況安排；第三步，解釋安排原因。",
         ["如果其中一方堅持唔讓，你會點？",
          "你點避免其他人仿效？",
          "事後你會點改善排隊安排？"],
         framework="【三步框架】\n1. 分開\n2. 安排\n3. 解釋"),

    card("situation", "你發現系統顯示嘅資料同市民手上文件唔一致。你會點做？",
         "長官，我會先停一停，核對兩邊資料，再請示或轉介。\n\n"
         "長官，第一步，核對兩邊來源；第二步，唔會即刻假設；第三步，請示上司或技術支援；第四步，向市民解釋跟進。",
         ["如果時間緊迫，你會點決定？",
          "你點記錄呢個差異？",
          "你點避免同類差異再出現？"],
         framework="【四步框架】\n1. 停\n2. 核對\n3. 請示\n4. 解釋"),

    card("situation", "一位同事請你幫佢代簽一份文件，話只係例行程序。你會點回應？",
         "長官，我會禮貌拒絕，並解釋原因。\n\n"
         "長官，我會咁講：「代簽唔符合程序，亦可能影響紀錄嘅準確性。建議你按正常程序處理。」",
         ["如果對方話你唔夠團隊精神，你會點？",
          "你點向主管反映？",
          "你覺得點樣可以避免同類請求？"],
         framework="【三步框架】\n1. 拒絕\n2. 建議\n3. 堅持"),

    card("situation", "你喺處理申請時發現一項你可能唔應該見到嘅個人資料。你會點做？",
         "長官，我會即時停止查閱，並向上司報告。\n\n"
         "長官，第一步，停止查閱；第二步，向上司報告；第三步，唔會記錄或討論；第四步，檢視點解會見到。",
         ["如果上司叫你唔好理，你會點？",
          "你點確保自己唔會記住呢啲資料？",
          "你覺得部門可以點改善權限設定？"],
         framework="【四步框架】\n1. 停止\n2. 報告\n3. 保密\n4. 檢視"),

    card("situation", "一位市民要求你用私人手機幫佢影低文件，話會快啲。你會點回應？",
         "長官，我會清楚拒絕，並解釋原因。\n\n"
         "長官，我會咁講：「我唔可以用私人裝置處理工作資料，會安排正式渠道幫你。」",
         ["如果市民話唔介意，你會點？",
          "你點解釋而唔令對方覺得被拒？",
          "你覺得點樣可以加快正式流程？"],
         framework="【三步框架】\n1. 拒絕\n2. 替代\n3. 堅持"),

    card("situation", "你發現一位同事連續幾日情緒低落，影響工作。你會點做？",
         "長官，我會先關心，再按需要反映。\n\n"
         "長官，第一步，私下關心同事；第二步，鼓勵尋求支援；第三步，影響工作或安全就向主管反映。",
         ["如果同事唔想講，你會點？",
          "你點平衡關心同尊重私隱？",
          "你覺得部門可以提供咩支援？"],
         framework="【三步框架】\n1. 關心\n2. 鼓勵\n3. 反映"),

    card("situation", "一位市民要求你優先處理佢嘅申請，話自己好急。你會點回應？",
         "長官，我會先了解，再按程序處理。\n\n"
         "長官，第一步，了解市民情況；第二步，如果有正式機制就協助；第三步，如果冇就解釋安排。",
         ["如果對方情緒激動，你會點？",
          "你點避免其他人覺得唔公平？",
          "你覺得現行機制有冇改善空間？"],
         framework="【三步框架】\n1. 了解\n2. 按程序\n3. 公平"),

    card("situation", "你喺櫃位發現一位市民嘅證件似乎係偽造。你會點處理？",
         "長官，我會保持冷靜，按程序處理。\n\n"
         "長官，第一步，保持冷靜；第二步，通知上司或相關同事；第三步，確保其他市民服務；第四步，事後記錄。",
         ["如果市民否認，你會點？",
          "你點保護自己同同事安全？",
          "事後你會點記錄？"],
         framework="【四步框架】\n1. 冷靜\n2. 通知\n3. 服務\n4. 記錄"),

    card("situation", "你同同事對一個個案嘅處理方法有分歧，市民喺旁邊等候。你會點做？",
         "長官，我會先處理市民，再私下討論。\n\n"
         "長官，第一步，暫停爭論，俾市民清晰下一步；第二步，私下討論；第三步，仍然分歧就請示上司。",
         ["如果同事堅持己見，你會點？",
          "你點向市民交代？",
          "事後你會點修補同同事嘅關係？"],
         framework="【三步框架】\n1. 市民優先\n2. 私下討論\n3. 請示"),

    card("situation", "你被指派帶隊去一間懷疑聘用非法勞工嘅餐廳。出發前你會點準備？",
         "長官，我會從情報、分工、風險、裝備、協調五方面準備。\n\n"
         "長官，第一，情報；第二，分工；第三，風險；第四，裝備；第五，協調。",
         ["如果情報顯示目標人物有同黨在附近，你會點調整部署？",
          "如果餐廳正在營業且有大量顧客，你會點控制場面？",
          "行動完成後，你會點向隊員做 debrief？"],
         framework="【五方面框架】\n1. 情報\n2. 分工\n3. 風險\n4. 裝備\n5. 協調"),

    # ============ department ============
    card("department", "有人以為入境處只係負責過關。你會用一個香港家庭嘅例子點解釋？",
         "長官，一個家庭有小朋友出世，會接觸到出生登記服務；之後申領身份證、"
         "申請特區護照，又會用到入境處嘅服務；到一家人出遊，"
         "口岸嘅出入境檢查先係旅程入面另一個環節。",
         ["揀其中一項，解釋點解資料準確對市民咁重要。",
          "你覺得邊一項服務最常被誤解？",
          "你會點向小朋友解釋入境處嘅工作？"],
         framework="【家庭生命周期框架】\n1. 出生：出生登記\n2. 成長：身份證、護照\n3. 出遊：口岸查驗\n4. 外傭：簽證審批"),

    card("department", "點解公眾要分清「口岸通」同 e-道？試用一句說話向旅客解釋。",
         "長官，「口岸通」幫你出發前了解口岸繁忙情況，方便揀路線；"
         "e-道就係合資格旅客到口岸後用嚟辦理出入境手續嘅自助通道。",
         ["如果平台顯示唔繁忙，可唔可以保證旅客幾分鐘內過關？",
          "你覺得呢兩個名容易混淆嗎？",
          "你會點向長者解釋？"],
         framework="【兩層框架】\n1. 口岸通：出發前資訊\n2. e-道：到口岸後手續"),

    card("department", "喺口岸遇到旅客同時問護照查驗同貨品申報，你點分清部門角色？",
         "長官，我會先答自己能核實嘅部分，再清楚轉介另一部分。\n\n"
         "長官，旅客嘅出入境手續屬入境處範疇，貨品申報就應向海關查詢。",
         ["如果你唔肯定應該轉介去邊，下一步係咩？",
          "你點避免俾錯指示？",
          "你覺得跨部門指示可以點改善？"],
         framework="【兩層框架】\n1. 入境處：出入境手續\n2. 海關：貨品申報"),

    card("department", "管理及支援部有咩職責？",
         "長官，據我理解，管理及支援部主要負責四方面：人事及行政管理、"
         "財務及物資管理、資訊科技及系統支援、培訓及發展。",
         ["你覺得邊一項對前線最重要？",
          "如果培訓不足，會點影響執法？",
          "你點理解「支援」嘅角色？"],
         framework="【四項框架】\n1. 人事行政\n2. 財務物資\n3. 資訊科技\n4. 培訓發展"),

    card("department", "遣送及訴訟部做啲乜？",
         "長官，據我理解，遣送及訴訟部主要負責四方面：處理免遣返聲請個案、"
         "處理相關訴訟、制定策略、執行遣送及遞解程序。",
         ["你覺得最難處理嘅係邊部分？",
          "點平衡人權同效率？",
          "你點向市民解釋呢個部門嘅工作？"],
         framework="【四項框架】\n1. 免遣返聲請個案\n2. 相關訴訟\n3. 策略制定\n4. 遣送及遞解"),

    card("department", "What's the duty of enforcement team?",
         "Sir/Madam, the enforcement team has four main duties: investigating immigration offences, "
         "prosecution work, deportation and removal, and detention centre operations.",
         ["Which duty do you think is most challenging?",
          "How does the team balance investigation and human rights?",
          "What skills are needed for this team?"],
         framework="【Four-duty framework】\n1. Investigate offences\n2. Prosecution work\n3. Deportation & removal\n4. Detention centre operations"),

    card("department", "What are the three main divisions of the Immigration Department?",
         "Sir/Madam, the three main divisions are Immigration Control, Visa & Documentation, "
         "and Civil Registration.",
         ["Which division interests you most?",
          "How do they work together?",
          "What is the role of Civil Registration?"],
         framework="【Three-division framework】\n1. Immigration Control\n2. Visa & Documentation\n3. Civil Registration"),

    card("department", "入境事務處嘅組織架構係點樣？",
         "長官，據我理解，入境事務處主要由七個部門組成：管制部、執法部、簽證及政策部、"
         "個人證件部、遣送審理及訴訟部、資訊系統部，以及管理及支援部。",
         ["邊個部門負責身份證？",
          "邊個部門負責免遣返聲請？",
          "你覺得邊個部門最前線？"],
         framework="【七部門框架】\n1. 管制部\n2. 執法部\n3. 簽證及政策部\n4. 個人證件部\n5. 遣送審理及訴訟部\n6. 資訊系統部\n7. 管理及支援部"),

    card("department", "Name the six branches under the Control Division.",
         "Sir/Madam, the six branches are Airport Division, Harbour Division, Boundary (Rail) Division, "
         "Boundary (Vehicles) Division, Boundary (Passenger) Division, and Control Support Section.",
         ["Which branch deals with the airport?",
          "What does Control Support Section do?",
          "Which branch is busiest?"],
         framework="【Six-branch framework】\n1. Airport\n2. Harbour\n3. Boundary (Rail)\n4. Boundary (Vehicles)\n5. Boundary (Passenger)\n6. Control Support Section"),

    card("department", "入境處有幾多個員工？",
         "長官，據我理解，入境事務處目前約有 8,712 名員工，其中入境事務隊人員約 7,221 人，"
         "文職人員約 1,505 人。",
         ["你覺得人手足夠嗎？",
          "點解文職人員咁重要？",
          "如果人手不足，你會點應對？"],
         framework="【數字框架】\n1. 總數：約 8,712\n2. 隊員：約 7,221\n3. 文職：約 1,505"),

    card("department", "有咩人事辦事處？",
         "長官，據我理解，入境事務處設有六間人事辦事處：港島、九龍、將軍澳、火炭、屯門、元朗。",
         ["你覺得邊區最需要？",
          "點解要分散咁多區？",
          "你點向市民介紹？"],
         framework="【六區框架】\n1. 港島\n2. 九龍\n3. 將軍澳\n4. 火炭\n5. 屯門\n6. 元朗"),

    card("department", "香港有幾司幾局？",
         "長官，據我理解，香港特別行政區政府設有三司十五局。",
         ["你講得出邊幾個局？",
          "邊個局同入境處最相關？",
          "三司同十五局點分工？"],
         framework="【三司十五局框架】\n1. 三司：政務、財政、律政\n2. 十五局：保安局最相關"),

    card("department", "公務員事務局局長係邊個？",
         "長官，據我理解，現任公務員事務局局長係楊何蓓茵女士。",
         ["佢負責咩政策？",
          "你點知呢個資訊？",
          "你覺得公務員事務局對入境處有咩影響？"],
         framework="【人物 + 職能框架】\n1. 人物：楊何蓓茵\n2. 職能：公務員管理"),

    card("department", "對香港政府嘅架構熟唔熟悉？",
         "長官，我對香港政府架構有基本認識。香港特別行政區政府由行政長官領導，"
         "三司統籌方向，十五局分工執行政策。入境事務處直屬保安局。",
         ["行政長官嘅角色係咩？",
          "三司同十五局點協調？",
          "紀律部隊包括邊啲部門？"],
         framework="【三層架構】\n1. 行政長官\n2. 三司十五局\n3. 紀律部隊 + 獨立機構"),

    card("department", "點睇官員問責制度？",
         "長官，我認為官員問責制度係香港特區政府提升管治水平嘅重要機制。"
         "問責制度針對政治官員，部門責任制就擴展到部門首長。",
         ["你覺得問責制度有效嗎？",
          "如果政策失敗但官員唔認錯，你會點睇？",
          "前線同事點樣體現問責？"],
         framework="【兩層框架】\n1. 政治問責\n2. 部門責任\n結尾：問責 = 承擔 + 改善"),

    card("department", "施政報告邊啲政策關入境處事？",
         "長官，據我理解，施政報告中有多項政策同入境處直接相關：維護國家安全、"
         "邊境管制及便利通關、人才引入計劃、大灣區及北部都會區發展。",
         ["你覺得邊項最影響前線？",
          "你點向市民解釋？",
          "你覺得仲有咩政策值得關注？"],
         framework="【四項框架】\n1. 國家安全\n2. 邊境管制及通關\n3. 人才引入\n4. 大灣區 / 北部都會區"),

    card("department", "對免遣返聲請有咩認識？",
         "長官，據我理解，免遣返聲請係指一個人在香港提出要求，避免被遣返或移交到另一個國家，"
         "因為佢聲稱如果返回原居地會面對酷刑、不人道或侮辱待遇、迫害或其他嚴重傷害。",
         ["你覺得制度有咩挑戰？",
          "點平衡人權同資源？",
          "你點向市民解釋？"],
         framework="【三層框架】\n1. 定義\n2. 機制：統一審核 + 上訴\n3. 挑戰：人權 vs 資源"),

    card("department", "咁多問題，政府仲搞免遣返聲請咪好差囉？",
         "長官，我明白市民會有呢個疑問，但我認為問題唔係「應唔應該做」，而係「點樣做得更好」。"
         "免遣返聲請制度係一個人權保障機制，香港作為國際城市，有責任遵守國際公約。",
         ["你覺得點加快審核？",
          "如果資源有限，你會點分配？",
          "你點回應市民不滿？"],
         framework="【三層框架】\n1. 承認：市民有疑問係正常\n2. 解釋：人權保障\n3. 改善：加快審核"),

    card("department", "贊唔贊成起集中營困住佢地？",
         "長官，我唔贊成呢個做法。第一，人權方面：強制拘禁大批聲請人，等同剝奪自由，"
         "違反《世界人權宣言》同國際公約；第二，國際形象方面：會令香港被視為踐踏人權。",
         ["咁點解決滯留問題？",
          "你覺得 detention 同集中營有咩分別？",
          "你點向支持呢個做法嘅市民解釋？"],
         framework="【兩層反對框架】\n1. 人權\n2. 形象"),

    card("department", "What is the Quality Migrant Admission Scheme (QMAS)?",
         "Sir/Madam, QMAS is a points-based immigration programme launched by Hong Kong in 2006 "
         "to attract highly skilled or talented individuals from overseas to settle in the city.",
         ["What are the eligibility criteria?",
          "How does it differ from TTPS?",
          "What is its impact on Hong Kong?"],
         framework="【Three-layer framework】\n1. What: points-based\n2. How: age, qualifications, experience\n3. Why: talent pool"),

    card("department", "講三個人才吸引計劃。",
         "長官，據我理解，香港目前主要有三項人才吸引計劃：高端人才通行證計劃（高才通）、"
         "優秀人才入境計劃（優才）、非本地畢業生留港／回港就業安排（IANG）。",
         ["邊個計劃最受歡迎？",
          "你點向申請人介紹？",
          "你覺得有咩改善空間？"],
         framework="【三計劃框架】\n1. 高才通\n2. 優才\n3. IANG"),

    card("department", "Name two major talent schemes managed by ImmD.",
         "Sir/Madam, two major talent schemes are the Quality Migrant Admission Scheme (QMAS) "
         "and the Top Talent Pass Scheme (TTPS).",
         ["What is the difference between them?",
          "Which one is more effective?",
          "How do you promote them overseas?"],
         framework="【Two-scheme framework】\n1. QMAS\n2. TTPS"),

    card("department", "幾時出電子簽證？點解要出電子簽證？",
         "長官，據我理解，入境事務處自 2021 年 12 月 28 日起正式推出電子簽證安排，"
         "並於 2022 年 11 月 29 日擴展至所有簽證類別。推出原因係提升便利性、效率同安全性。",
         ["電子簽證有咩風險？",
          "你點協助長者？",
          "你覺得未來會唔會全面電子化？"],
         framework="【三層框架】\n1. 時間\n2. 原因：便利、效率、安全\n3. 平衡：照顧長者"),

    card("department", "除左護照仲有無其他證件？",
         "長官，除咗香港特區護照，入境事務處亦簽發多種證件：香港身份證、回港證、"
         "簽證身份書，以及往來港澳通行證（由內地簽發，但入境處負責查驗）。",
         ["你點區分佢哋？",
          "邊種最常用？",
          "你點向旅客解釋？"],
         framework="【四證框架】\n1. 特區護照\n2. 身份證\n3. 回港證\n4. 簽證身份書"),

    card("department", "講下有咩簽證你識？",
         "長官，據我理解，入境事務處處理多種簽證：旅遊／探親簽證、商務簽證、"
         "學生簽證、工作簽證、投資／企業家簽證。",
         ["邊種最複雜？",
          "你點審核？",
          "你覺得有咩風險？"],
         framework="【五簽證框架】\n1. 旅遊\n2. 商務\n3. 學生\n4. 工作\n5. 投資"),

    card("department", "有幾多個免簽證國家？",
         "長官，據我理解，香港特區護照持有人目前可免簽證前往約 174 個國家及地區。",
         ["你講得出三個嗎？",
          "呢個數字點更新？",
          "你覺得有咩影響？"],
         framework="【數字 + 意義框架】\n1. 數字：約 174\n2. 意義：國際認受性"),

    card("department", "What types of travel documents does ImmD issue?",
         "Sir/Madam, the Immigration Department issues the HKSAR Passport, "
         "the Document of Identity for Visa Purposes, the Re-entry Permit, and the Seaman's Identity Book.",
         ["Which one is most common?",
          "What is the DI for?",
          "How do you prevent forgery?"],
         framework="【Four-document framework】\n1. HKSAR Passport\n2. Document of Identity\n3. Re-entry Permit\n4. Seaman's Identity Book"),

    card("department", "香港特區護照有效期係幾耐？",
         "長官，據我理解，香港特區護照一般有效期為 10 年，而兒童護照（16 歲以下）一般為 5 年。",
         ["兒童護照呢？",
          "過期點續？",
          "你點提醒市民？"],
         framework="【兩類有效期】\n1. 成人：10 年\n2. 兒童：5 年"),

    card("department", "香港護照可以免簽證去幾多個國家？講出3個最新可以免簽證去到嘅國家地區。",
         "長官，據我理解，香港特區護照持有人目前可免簽證前往約 174 個國家及地區。"
         "近期新增嘅包括阿爾巴尼亞、亞美尼亞同阿塞拜疆。",
         ["呢啲資訊邊度查？",
          "你點確保準確？",
          "你覺得仲有咩地方值得爭取？"],
         framework="【數字 + 例子框架】\n1. 數字：約 174\n2. 例子：阿爾巴尼亞、亞美尼亞、阿塞拜疆"),

    card("department", "你覺得香港特區護照可以加入咩防偽特徵？",
         "長官，我認為可以加入動態 QR Code、區塊鏈驗證、生物特徵晶片等防偽特徵。"
         "但要考慮成本效益同私隱保護。",
         ["你覺得仲有咩科技可以用？",
          "成本效益點衡量？",
          "你點確保私隱？"],
         framework="【三層框架】\n1. 動態 QR Code\n2. 區塊鏈驗證\n3. 生物特徵晶片"),

    card("department", "智能身份證有咩特點？",
         "長官，據我理解，智能身份證有以下防偽特點：透明窗口、激光影像、"
         "彩色紫外線圖案、觸覺浮雕特徵、彩虹印刷、光學變色油墨、縮微文字印刷。",
         ["邊項最難偽造？",
          "你點向市民解釋？",
          "你覺得可以再加咩？"],
         framework="【七特點框架】\n1. 透明窗口\n2. 激光影像\n3. 彩色紫外線圖案\n4. 觸覺浮雕\n5. 彩虹印刷\n6. 光學變色油墨\n7. 縮微文字印刷"),

    card("department", "幫手諗吓入境處仲有無更創新的科技應用？",
         "長官，我認為可以考慮智慧排隊系統、藍牙定位、視像傳譯等。"
         "但要考慮可行性、成本同私隱。",
         ["你覺得可行嗎？",
          "有咩風險？",
          "你點說服管理層？"],
         framework="【三層框架】\n1. 智慧排隊\n2. 藍牙定位\n3. 視像傳譯"),

    card("department", "入境處新總部喺邊？新總部有咩特點？",
         "長官，據我理解，入境事務處新總部位於將軍澳寶邑路 61 號，於 2024 年 6 月正式啟用。"
         "由「行政大樓」及「執法大樓」組成，引入多項環保、智能及人性化元素。",
         ["你覺得點解要分兩座大樓？",
          "有咩環保元素？",
          "你點向市民介紹？"],
         framework="【三層框架】\n1. 位置\n2. 結構：行政大樓 + 執法大樓\n3. 特點：環保、智能、人性化"),

    card("department", "入境事務主任應具備的特質？",
         "長官，我認為入境事務主任應具備五項特質：誠信正直、責任感強、冷靜果斷、"
         "抗壓能力、團隊合作。",
         ["你覺得自己最符合邊項？",
          "最難培養嘅係邊項？",
          "你點證明？"],
         framework="【五特質框架】\n1. 誠信正直\n2. 責任感\n3. 冷靜果斷\n4. 抗壓能力\n5. 團隊合作"),

    card("department", "做入境事務處主任要咩特質？",
         "長官，除咗誠信正直、責任感強、冷靜果斷同抗壓能力，我認為「溝通能力」尤其重要。",
         ["溝通能力點重要？",
          "你點提升？",
          "你點評估自己？"],
         framework="【五特質框架】\n1. 誠信\n2. 責任感\n3. 冷靜果斷\n4. 抗壓\n5. 溝通能力"),

    card("department", "What is the role of the Immigration Service Institute?",
         "Sir/Madam, the Immigration Service Institute of Training and Development (ISITD) "
         "is the training arm of the Hong Kong Immigration Department, responsible for recruitment, "
         "induction, in-service training, and career development.",
         ["Why is training important for immigration officers?",
          "What kind of training is most needed?",
          "How do you evaluate training effectiveness?"],
         framework="【Three-layer framework】\n1. What: training arm\n2. Scope: recruitment, induction, in-service\n3. Why: complex work"),

    card("department", "有無去招聘日？",
         "長官，我有去過入境事務處嘅招聘日。我了解到部門嘅工作範圍、晉升階梯同培訓安排。",
         ["你學到咩？",
          "有咩印象深刻？",
          "你覺得招聘日有幫助嗎？"],
         framework="【三層框架】\n1. 有去過\n2. 了解到：工作範圍、晉升、培訓\n3. 幫助：了解文化"),

    # ============ national ============
    card("national", "邊個係中聯辦主任？",
         "長官，據我理解，現任中央人民政府駐香港特別行政區聯絡辦公室主任係周霁。",
         ["佢最近有咩公開講話？",
          "中聯辦嘅角色係咩？",
          "你點知呢個資訊？"],
         framework="【人物 + 職能框架】\n1. 人物：周霁\n2. 職能：代表中央處理香港事務"),

    card("national", "外交部部長係邊個？",
         "長官，據我理解，現任外交部部長係王毅。",
         ["佢最近有咩外訪？",
          "外交部部長同發言人有咩分別？",
          "你點理解中國外交？"],
         framework="【人物 + 職能框架】\n1. 人物：王毅\n2. 職能：對外關係、領事保護"),

    card("national", "講最近外交部的一次發言。",
         "長官，我留意到外交部發言人林劍喺 2026 年 12 月 5 日嘅例行記者會上，"
         "回應有關打擊跨境電信網絡詐騙嘅問題。發言人表示，中方同緬甸等國積極合作，"
         "打擊跨境電信網絡詐騙犯罪，取得顯著成效。",
         ["你覺得點解要打擊跨境詐騙？",
          "入境處可以點配合？",
          "你點向市民解釋？"],
         framework="【四層框架】\n1. 日期 + 發言人：2026-12-05，林劍\n2. 內容：打擊跨境電詐\n3. 成效：維護人民財產安全\n4. 啟示：國際合作"),

    card("national", "邊個講架個一次發言？",
         "長官，該次發言係由外交部發言人林劍主持。",
         ["你點確認發言人身份？",
          "發言人嘅角色係咩？",
          "你點確保資訊準確？"],
         framework="【人物 + 角色框架】\n1. 人物：林劍\n2. 角色：代表外交部回應國際事務"),

    card("national", "維護國家安全領域係咩？揀兩個領域俾指令同事。",
         "長官，國家安全涵蓋多個領域，包括政治安全、國土安全、軍事安全、經濟安全、"
         "文化安全、社會安全、科技安全、網絡安全、生態安全等。\n\n"
         "長官，如果我要指令同事，我會揀「網絡安全」同「經濟安全」。",
         ["你覺得入境處最相關嘅領域係邊個？",
          "你點指令同事？",
          "你點評估風險？"],
         framework="【三層框架】\n1. 定義：國家安全涵蓋多領域\n2. 兩個例子：網絡安全 + 經濟安全\n3. 入境處最相關：政治安全 + 網絡安全"),

    card("national", "國家安全法對入境工作有咩影響？",
         "長官，《香港國安法》令入境處工作更強調「國家安全評估」。"
         "具體影響包括：嚴格出入境管制、簽證審批更重視風險評估、"
         "加強情報分析、深化反恐合作。",
         ["你覺得最難執行嘅部分係咩？",
          "點平衡便利同安全？",
          "你點向前線同事解釋？"],
         framework="【四影響框架】\n1. 出入境管制\n2. 簽證審批\n3. 情報分析\n4. 反恐合作"),

    card("national", "粵港澳大灣區除香港，講6個地方。",
         "長官，粵港澳大灣區除咗香港，仲包括澳門、廣州、深圳、珠海、佛山、東莞、"
         "惠州、中山、江門同肇慶。\n\n"
         "長官，如果只講六個內地城市，我會揀廣州、深圳、珠海、佛山、東莞同中山。",
         ["你覺得邊個城市同香港最密切？",
          "入境處可以點配合？",
          "你點向市民介紹？"],
         framework="【六城市框架】\n1. 廣州\n2. 深圳\n3. 珠海\n4. 佛山\n5. 東莞\n6. 中山"),

    card("national", "中國的外交政策係點樣？",
         "長官，中國外交政策以「獨立自主的和平外交」為核心。"
         "具體原則包括：尊重主權、反對霸權、推動「人類命運共同體」，"
         "並以合作共贏為基本方針。",
         ["你點理解「人類命運共同體」？",
          "呢個政策對香港有咩影響？",
          "你點向外國旅客解釋？"],
         framework="【三層框架】\n1. 核心：獨立自主和平外交\n2. 原則：尊重主權、反霸權\n3. 對香港：橋樑角色"),

    card("national", "知唔知155既全寫？",
         "長官，「155」嘅全寫係「中國共產黨第二十次全國代表大會」。",
         ["你點理解呢個會議？",
          "同香港有咩關係？",
          "你點確保資訊準確？"],
         framework="【全寫 + 意義框架】\n1. 全寫：中國共產黨第二十次全國代表大會\n2. 時間：2022 年 10 月"),

    card("national", "155入面講過啲咩野？",
         "長官，據我理解，「155」報告提出高舉中國特色社會主義偉大旗幟，"
         "全面貫徹新時代中國特色社會主義思想，為全面建設社會主義現代化國家、"
         "全面推進中華民族偉大復興而團結奮鬥。",
         ["你覺得對香港有咩啟示？",
          "你點理解「現代化」？",
          "你點向市民解釋？"],
         framework="【三層框架】\n1. 主題\n2. 方向：高質量發展、科技、國安\n3. 對香港：科技、金融、綠色"),

    card("national", "155：關於香港部分？",
         "長官，「155」報告有關香港嘅部分，主要包括四方面：堅持「一國兩制」、"
         "落實國家安全、支持香港發展、保持繁榮穩定。",
         ["你覺得最關鍵係邊項？",
          "入境處可以點貢獻？",
          "你點理解「一國兩制」？"],
         framework="【四項框架】\n1. 一國兩制\n2. 國家安全\n3. 支持發展\n4. 繁榮穩定"),

    card("national", "有人認為香港同內地越黎越似，你點睇？",
         "長官，我明白呢個觀察，但我認為要區分「融合」同「同化」。"
         "隨住大灣區融合，教育、就業、創科等領域嘅交流加深，"
         "生活方式逐步拉近，呢個係自然現象；但香港仍然保留獨立嘅法律制度、"
         "出入境管制、貨幣同國際定位。",
         ["你覺得呢個趨勢好唔好？",
          "有咩風險？",
          "你點向市民解釋？"],
         framework="【三層框架】\n1. 承認：融合係自然現象\n2. 區分：融合 ≠ 同化\n3. 價值：一國兩制下嘅獨特性"),

    card("national", "解釋三層防範機制。",
         "長官，三層防範機制係香港特區政府為加強反恐能力而設立嘅架構，包含三個層級。"
         "最高層係行政長官反恐督導組，負責制定方針策略；"
         "第二層係保安局局長反恐統籌組，負責協調各部門合作；"
         "第三層係七個跨部門工作小組，負責具體執行反恐措施。",
         ["入境處喺邊一層參與？",
          "你覺得最有效嘅係邊層？",
          "你點向市民解釋？"],
         framework="【三層框架】\n1. 最高：行政長官督導組\n2. 第二：保安局統籌組\n3. 第三：七個工作小組"),

    card("national", "知唔知跨部門反恐專責組？",
         "長官，我知道。跨部門反恐專責組係香港特區政府於 2018 年成立嘅一個跨紀律部隊平台，"
         "專責加強全港嘅反恐能力。成員包括警務處、入境事務處、香港海關、懲教署、消防處同政府飛行服務隊。",
         ["佢哋做啲咩？",
          "入境處嘅角色係咩？",
          "你點評價成效？"],
         framework="【三層框架】\n1. 成立：2018 年\n2. 成員：六個紀律部隊\n3. 工作：情報交流、聯合演練"),

    card("national", "跨部門反恐專責組係做啲咩？",
         "長官，跨部門反恐專責組負責協調各紀律部隊嘅反恐工作。"
         "具體工作包括：情報交流、聯合演練、公眾教育。",
         ["入境處喺當中做咩？",
          "你覺得最需要改善嘅係咩？",
          "你點向市民介紹？"],
         framework="【三工作框架】\n1. 情報交流\n2. 聯合演練\n3. 公眾教育"),

    card("national", "入境處近兩三個月除咗打擊非法勞工之外仲有做啲乜？",
         "長官，據我留意，入境處近兩三個月除咗持續打擊非法勞工，仲有以下工作："
         "進行跨境假結婚犯罪集團聯合行動；推動新型 e-道同大型活動通關安排；"
         "與旅遊業監管局採取聯合行動。",
         ["你覺得邊項工作最有意義？",
          "跨境假結婚點打擊？",
          "新 e-道有咩好處？"],
         framework="【三工作框架】\n1. 跨境假結婚聯合行動\n2. 新型 e-道 + 大型活動通關\n3. 與旅遊業監管局聯合行動"),

    card("national", "點解要設立一條新打擊非法勞工熱線？",
         "長官，設立新「打擊非法勞工熱線」主要有三個原因：加強市民參與、"
         "提升舉報效率、更有效打擊非法勞工問題。",
         ["你覺得熱線有用嗎？",
          "點鼓勵市民舉報？",
          "點保護舉報人？"],
         framework="【三原因框架】\n1. 市民參與\n2. 舉報效率\n3. 有效打擊"),

    card("national", "針對非法勞工有咩罰則？",
         "長官，據我理解，在香港，非法勞工同僱用非法勞工嘅僱主都會面臨嚴厲罰則："
         "非法勞工可被判監及遣返；僱主最高可被判罰款 50 萬港元及監禁 10 年。",
         ["你覺得罰則足夠嗎？",
          "點向僱主宣傳？",
          "你點執行？"],
         framework="【兩層罰則框架】\n1. 非法勞工：判監 + 遣返\n2. 僱主：最高罰款 50 萬 + 監禁 10 年"),

    card("national", "「十五五」規劃的全稱是什麼？它與香港有什麼關係？",
         "長官，「十五五」規劃即《中華人民共和國國民經濟和社會發展第十五個五年規劃綱要》，"
         "是國家 2026–2030 年的發展藍圖。規劃明確支持香港鞏固國際金融、航運、貿易中心地位，"
         "並提出支持香港建設國際創科中心及發展北部都會區。",
         ["十五五規劃與十四五規劃最大的分別是什麼？",
          "你認為入境處可以在哪一方面配合十五五規劃？",
          "如果立法會議員問你十五五規劃如何惠及香港市民，你會怎樣回答？"],
         framework="【三層框架】\n1. 全稱\n2. 香港關係：金融、航運、貿易、創科\n3. 入境處：人才流動 + 口岸便利化"),

    card("national", "十五五規劃提出支持香港發展「八大中心」，你能說出其中四項嗎？",
         "長官，十五五規劃延續十四五方向，支持香港發展「八大中心」。"
         "其中四項包括：國際金融中心、國際航運中心、國際貿易中心，以及國際創新科技中心。"
         "其餘四項係國際航空樞紐、區域知識產權貿易中心、中外文化藝術交流中心，"
         "同亞太區國際法律及爭議解決服務中心。",
         ["哪一個中心與入境處的工作最相關？",
          "你認為香港應該優先發展哪一個中心？為什麼？",
          "如果外國商會質疑香港的營商環境，你會怎樣回應？"],
         framework="【八大中心框架】\n1. 金融\n2. 航運\n3. 貿易\n4. 創科\n5. 航空樞紐\n6. 知識產權貿易\n7. 文化藝術交流\n8. 法律及爭議解決"),

    card("national", "十五五規劃如何處理「粵港澳大灣區」及「北部都會區」的發展？",
         "長官，十五五規劃繼續強調高質量建設粵港澳大灣區，並支持香港發展北部都會區，"
         "與深圳前海、河套等地區深度合作。規劃亦提出便利跨境人員、貨物、資金及數據流動。",
         ["北部都會區與入境處的工作有什麼關係？",
          "你認為通關便利化會帶來什麼風險？",
          "如果兩地制度有差異，你認為應該如何處理？"],
         framework="【三層框架】\n1. 大灣區\n2. 北部都會區\n3. 入境處：通關便利化"),

    card("national", "十五五規劃對「人才」有什麼論述？入境處如何配合？",
         "長官，十五五規劃提出加快建設世界重要人才中心和創新高地，"
         "實施更加積極、開放、有效的人才政策。入境處負責執行多項人才入境計劃，"
         "例如高才通、優才計劃、非本地畢業生留港安排等。",
         ["你認為現有的人才計劃有什麼不足？",
          "如果有人在網上批評人才計劃「搶本地人飯碗」，你會怎樣回應？",
          "入境處可以如何在審批人才申請時把關？"],
         framework="【三層框架】\n1. 國家論述\n2. 入境處角色\n3. 改善：跨計劃協調"),

    card("national", "十五五規劃有沒有提及「國家安全」？對入境處有什麼啟示？",
         "長官，十五五規劃強調統籌發展和安全，提出要堅定維護國家主權、安全、發展利益，"
         "並完善國家安全法治體系。對入境處而言，這意味著在出入境管制、簽證審批、"
         "情報分析及反恐合作等方面，都要更重視國家安全風險評估。",
         ["你認為如何在便利與安全之間取得平衡？",
          "如果一位旅客被拒入境後投訴「政治迫害」，你會怎樣回應？",
          "入境處前線同事應如何識別國安風險？"],
         framework="【三層框架】\n1. 國家論述\n2. 入境處\n3. 平衡：風險為本"),

    card("national", "十五五規劃對「綠色發展」及「數字經濟」有什麼著墨？與入境處有什麼關係？",
         "長官，十五五規劃提出加快發展數字經濟，推動人工智能、大數據、雲計算等與實體經濟深度融合，"
         "並強調綠色低碳發展。入境處近年推動電子簽證、e-道、智慧排隊系統等，正是配合數字經濟方向。",
         ["你認為入境處可以如何進一步電子化？",
          "電子化會帶來什麼風險？",
          "如果長者不懂使用電子服務，你會怎樣協助他們？"],
         framework="【三層框架】\n1. 數字經濟 + 綠色低碳\n2. 入境處：電子簽證、e-道\n3. 風險：系統故障、資安"),

    card("national", "十五五規劃提出「高水平對外開放」，對香港及入境處有什麼影響？",
         "長官，十五五規劃強調穩步擴大制度型開放，推動貿易和投資自由化便利化。"
         "香港作為國際城市，會吸引更多外國企業和人才來港。入境處需要優化簽證審批、"
         "口岸通關及人才入境安排，以配合國家對外開放的大方向。",
         ["你認為香港應如何吸引更多外國企業？",
          "如果外國記者申請簽證被拒，你會怎樣解釋？",
          "入境處可以如何加強與外國領事館的溝通？"],
         framework="【三層框架】\n1. 高水平對外開放\n2. 香港\n3. 入境處：簽證、通關"),

    card("national", "十五五規劃與「一帶一路」有什麼關係？入境處可以如何參與？",
         "長官，十五五規劃提出高質量共建「一帶一路」，強調政策溝通、設施聯通、"
         "貿易暢通、資金融通、民心相通。香港作為「一帶一路」的重要節點，"
         "可以發揮金融、法律、航運等優勢。",
         ["你認為入境處應否為「一帶一路」國家提供簽證便利？",
          "這樣做會有什麼風險？",
          "你會怎樣向市民解釋這些安排？"],
         framework="【三層框架】\n1. 一帶一路五通\n2. 香港\n3. 入境處：簽證便利"),

    card("national", "十五五規劃提出「教育強國」，對香港的教育及人才流動有什麼影響？",
         "長官，十五五規劃強調加快建設教育強國，推動高等教育高質量發展。"
         "香港有多所世界知名大學，可以吸引更多海外及內地學生來港升學。"
         "入境處負責處理學生簽證及非本地畢業生留港安排，需要配合教育政策的發展。",
         ["你認為香港應否放寬非本地生比例？",
          "如果學生簽證申請人逾期居留，你會怎樣處理？",
          "入境處可以如何與大學合作，確保學生遵守簽證條件？"],
         framework="【三層框架】\n1. 教育強國\n2. 香港\n3. 入境處：學生簽證 + IANG"),

    card("national", "十五五規劃提出「健康中國」，對跨境醫療及人員流動有什麼影響？",
         "長官，十五五規劃強調全面推進健康中國建設，提升醫療服務水平。"
         "隨著大灣區融合，跨境醫療、長者福利等安排會增加兩地人員流動。"
         "入境處需要處理相關的簽證、居留及出入境安排。",
         ["你認為跨境醫療會帶來什麼出入境問題？",
          "如果長期病患者需要頻繁往返兩地，你會怎樣協助？",
          "入境處可以如何與醫務衞生局協調？"],
         framework="【三層框架】\n1. 健康中國\n2. 大灣區\n3. 入境處：簽證、居留"),

    # ============ news ============
    card("news", "重建後的皇崗口岸採用了什麼新的通關模式？對旅客有什麼好處？",
         "長官，重建後的皇崗口岸採用「一地兩檢」及「合作查驗、一次放行」模式。"
         "已登記的旅客使用自助通道時，只需排隊一次及出示一次證件，"
         "便可完成港深兩地出入境手續。整體通關時間由約 30 分鐘縮短至約 5 分鐘。",
         ["哪些人士符合資格登記使用「合作查驗」自助通道？",
          "如果旅客沒有登記，可以使用什麼通道？",
          "你覺得這個模式對入境處前線同事的工作有什麼影響？"],
         "2026-10-06", "https://www.immd.gov.hk/hkt/press/press-releases/20261006.html",
         framework="【三層框架】\n1. 模式：一地兩檢 + 合作查驗\n2. 好處：30 分鐘 → 5 分鐘\n3. 影響：前線需熟悉兩地系統"),

    card("news", "重建後的皇崗口岸何時正式開通？它的定位是什麼？",
         "長官，重建後的皇崗口岸於 2026 年 10 月 12 日上午 6 時 30 分正式開通。"
         "它的定位是港深之間最重要的 24 小時客運陸路口岸。設計通關流量為每日 20 萬人次。",
         ["皇崗口岸與落馬洲口岸在通關模式上有什麼分別？",
          "24 小時通關對旅客有什麼實際好處？",
          "如果口岸人流超出設計容量，你認為可以怎樣應對？"],
         "2026-10-11", "https://www.news.gov.hk/chi/2026/10/20261011/20261011_153039_649.html",
         framework="【三層框架】\n1. 時間：2026-10-12\n2. 定位：24 小時\n3. 應變：人流超出時"),

    card("news", "入境處推出了什麼新的流動應用程式？它有什麼用途？",
         "長官，入境處於 2026 年 9 月 16 日推出「Go香港」流動應用程式，"
         "讓合資格的經常訪港旅客可以抵港前用手機申請登記 e-道，提早完成登記手續。",
         ["是否下載了程式就代表人人可以使用 e-道？",
          "旅客使用前需要核對什麼？",
          "你覺得這個安排對經常訪港的商務旅客有什麼幫助？"],
         "2026-09-16", "https://www.immd.gov.hk/hks/press/press_releases.html",
         framework="【三層框架】\n1. 日期：2026-09-16\n2. 用途：抵港前登記 e-道\n3. 提醒：下載 ≠ 人人可用"),

    card("news", "2026 年 10 月 30 日公布的 APEC 商務旅遊證安排有什麼變化？",
         "長官，2026 年 10 月 30 日公布，由 2026 年 11 月 1 日起，"
         "已獲香港預先批准的 APEC 商務旅遊證持有人，免簽證留港期限延長至 90 日。",
         ["是否所有 APEC 商務旅遊證持卡人都自動適用？",
          "延長逗留期對香港經濟有什麼潛在影響？",
          "你會怎樣向商務旅客解釋這個新安排？"],
         "2026-10-30", "https://www.immd.gov.hk/hks/press/press_releases.html",
         framework="【三層框架】\n1. 日期：2026-10-30 公布\n2. 變化：延長至 90 日\n3. 條件：已獲預先批准"),

    card("news", "2026 年香港特區護照新增了哪些免簽證目的地？",
         "長官，2026 年 7 月 27 日起，香港特區護照持有人可免簽證前往尼加拉瓜及所羅門群島；"
         "2026 年 1 月 30 日起可免簽證前往阿塞拜疆。此外，斯里蘭卡於 2026 年 4 月 13 日起"
         "給予香港特區護照持有人落地簽證便利。",
         ["這些資訊在哪裡可以查證？",
          "免簽安排對市民出遊有什麼實際影響？",
          "你覺得入境處可以怎樣宣傳這些新安排？"],
         "2026-07-27", "https://www.immd.gov.hk/hks/press/press_releases.html",
         framework="【三層框架】\n1. 2026-07-27：尼加拉瓜、所羅門群島\n2. 2026-01-30：阿塞拜疆\n3. 2026-04-13：斯里蘭卡落地簽"),

    card("news", "2026 年施政報告宣布延長哪一項與人才留港有關的試行安排？",
         "長官，2026 年施政報告宣布延長本港大學大灣區校園畢業生納入"
         "「留港／回港就業安排」的試行安排，為期兩年。",
         ["這項安排適用於哪些畢業生？",
          "你覺得延長安排對香港人才庫有什麼影響？",
          "入境處在這項政策中扮演什麼角色？"],
         "2026-09-16", "https://www.news.gov.hk/eng/2026/09/20260916/20260916_095230_867.html",
         framework="【三層框架】\n1. 政策：延長兩年\n2. 對象：大灣區校園畢業生\n3. 影響：人才庫 + 入境處審批"),

    card("news", "2026 年施政報告提出放寬「高才通」哪一方面的續簽要求？",
         "長官，2026 年施政報告提出放寬初創科企人才在「高才通」下的續簽要求。"
         "獲指定公營機構支持的初創科企經營者，可在申請續簽時獲豁免提供公司收入證明等要求。",
         ["為什麼初創科企經營者續簽時可能面對困難？",
          "這項放寬安排會不會帶來濫用風險？",
          "你覺得入境處審批續簽時最需要考慮什麼？"],
         "2026-09-16", "https://policyaddress.gov.hk/2026/tc/chapter3.html",
         framework="【三層框架】\n1. 政策：放寬初創科企續簽\n2. 條件：獲指定公營機構支持\n3. 風險：濫用"),

    card("news", "2026 年施政報告提出新增什麼簽證類別？目的是什麼？",
         "長官，2026 年施政報告提出新增簽證類別，容許非本地人士來港參與政府政策局和部門認可的短期培訓課程，"
         "助力香港發展為區域培訓中心。",
         ["短期培訓簽證與一般工作簽證有什麼分別？",
          "這項措施對香港有什麼好處？",
          "入境處審批這類申請時需要注意什麼？"],
         "2026-09-16", "https://policyaddress.gov.hk/2026/tc/chapter3.html",
         framework="【三層框架】\n1. 政策：短期培訓簽證\n2. 目的：區域培訓中心\n3. 審批：課程認可"),

    card("news", "入境處近月的反非法勞工行動中，其中一次大型行動拘捕了多少人？",
         "長官，據我留意，例如 2026 年 11 月 9 日的行動拘捕了 25 人；"
         "2026 年 6 月 12 日的行動拘捕了 34 人。入境處持續在各區進行反非法勞工行動。",
         ["非法勞工和僱用非法勞工的僱主分別面對什麼罰則？",
          "入境處如何獲取情報打擊非法勞工？",
          "你覺得市民舉報對打擊非法勞工有多重要？"],
         "2026-11-09", "https://www.immd.gov.hk/hks/press/press_releases.html",
         framework="【三層框架】\n1. 2026-11-09：25 人\n2. 2026-06-12：34 人\n3. 市民舉報"),

    card("news", "入境處 2026 年 11 月搗破了什麼類型的犯罪集團？",
         "長官，入境處於 2026 年 11 月 6 日搗破一個跨境偽證及非法勞工集團。"
         "這類集團通常涉及製造或使用虛假證件，並安排非法勞工在港工作。",
         ["偽證集團對香港社會有什麼危害？",
          "入境處可以怎樣加強情報收集？",
          "你覺得刑罰是否足夠阻嚇？"],
         "2026-11-06", "https://www.immd.gov.hk/hks/press/press_releases.html",
         framework="【三層框架】\n1. 2026-11-06：跨境偽證 + 非法勞工\n2. 危害：身份核實 + 其他犯罪\n3. 應對：情報 + 跨部門"),

    card("news", "入境處與旅遊業監管局採取了什麼聯合行動？",
         "長官，入境處與旅遊業監管局於 2026 年多次採取聯合行動打擊非法勞工，"
         "例如 2026 年 11 月 24 日的行動拘捕一人，10 月 7 日及 9 月 9 日的行動各拘捕兩人。",
         ["為什麼旅遊行業容易出現非法勞工問題？",
          "跨部門合作有什麼好處？",
          "你覺得這類行動應該多久進行一次？"],
         "2026-11-24", "https://www.immd.gov.hk/hks/press/press_releases.html",
         framework="【三層框架】\n1. 2026-11-24：拘捕 1 人\n2. 2026-10-07 / 09-09：各拘捕 2 人\n3. 原因：季節性 + 跨部門合作"),

    card("news", "2026 年其中一宗免遣返聲請司法覆核案件中，法庭的取態是什麼？",
         "長官，2026 年 5 月的一宗案件中，申請人聲稱因欠債被追討而不敢返回原居地。"
         "上訴委員會裁定其受傷害程度未達酷刑定義的最低水平。"
         "法庭拒絕其司法覆核許可申請，並指出法庭在審理司法覆核時的責任不是重新評估免遣返申請。",
         ["免遣返聲請的統一審核機制涵蓋哪些風險？",
          "為什麼法庭不會重新評估申請人的案情？",
          "你覺得這個制度對香港的資源造成什麼壓力？"],
         "2026-05-28", "https://v2.hklii.hk/tc/cases/hkcfi/2026/3054",
         framework="【三層框架】\n1. 2026-05：私人債務案件\n2. 裁決：未達酷刑標準\n3. 啟示：機制把關 + 程序公平"),
]


# ============================================================
# DATABASE INITIALIZATION AND MIGRATION
# ============================================================

REPAIR_KEY = "migration_free_trial_repair_v2"


def initialize_database():
    conn = db()

    conn.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        name TEXT UNIQUE NOT NULL,
        pwd TEXT NOT NULL,
        trial_used INTEGER NOT NULL DEFAULT 0
    );

    CREATE TABLE IF NOT EXISTS orders (
        ref TEXT PRIMARY KEY,
        uid INTEGER NOT NULL REFERENCES users(id),
        amount INTEGER NOT NULL,
        paid INTEGER NOT NULL DEFAULT 0,
        checkout TEXT UNIQUE
    );

    CREATE TABLE IF NOT EXISTS runs (
        uid INTEGER PRIMARY KEY REFERENCES users(id),
        start REAL NOT NULL,
        cards TEXT NOT NULL,
        finished INTEGER NOT NULL DEFAULT 0,
        is_trial INTEGER NOT NULL DEFAULT 0,
        skipped TEXT NOT NULL DEFAULT '[]',
        time_offset REAL NOT NULL DEFAULT 0
    );

    CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        section TEXT NOT NULL,
        question TEXT NOT NULL,
        answer TEXT NOT NULL,
        follow TEXT NOT NULL DEFAULT '[]',
        framework TEXT NOT NULL DEFAULT '',
        published TEXT NOT NULL DEFAULT '',
        source TEXT NOT NULL DEFAULT '',
        enabled INTEGER NOT NULL DEFAULT 1
    );

    CREATE TABLE IF NOT EXISTS responses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        uid INTEGER NOT NULL REFERENCES users(id),
        run_start REAL NOT NULL,
        card_idx INTEGER NOT NULL,
        text TEXT NOT NULL DEFAULT '',
        audio_file TEXT NOT NULL DEFAULT '',
        updated REAL NOT NULL,
        score INTEGER,
        comment TEXT NOT NULL DEFAULT '',
        scored_by INTEGER REFERENCES users(id),
        scored_at REAL,
        question_text TEXT NOT NULL DEFAULT ''
    );

    CREATE UNIQUE INDEX IF NOT EXISTS resp_key
    ON responses(uid,run_start,card_idx);

    CREATE TABLE IF NOT EXISTS payment_proofs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        uid INTEGER NOT NULL REFERENCES users(id),
        filename TEXT NOT NULL,
        original_name TEXT NOT NULL DEFAULT '',
        mime TEXT NOT NULL DEFAULT '',
        amount INTEGER NOT NULL DEFAULT 0,
        note TEXT NOT NULL DEFAULT '',
        status TEXT NOT NULL DEFAULT 'pending',
        created REAL NOT NULL,
        reviewed_by INTEGER REFERENCES users(id),
        reviewed_at REAL
    );

    CREATE TABLE IF NOT EXISTS settings (
        key TEXT PRIMARY KEY,
        value TEXT NOT NULL DEFAULT ''
    );
    """)

    migrations = {
        "users": {
            "trial_used": "INTEGER NOT NULL DEFAULT 0",
        },
        "runs": {
            "is_trial": "INTEGER NOT NULL DEFAULT 0",
            "skipped": "TEXT NOT NULL DEFAULT '[]'",
            "time_offset": "REAL NOT NULL DEFAULT 0",
        },
        "questions": {
            "framework": "TEXT NOT NULL DEFAULT ''",
            "published": "TEXT NOT NULL DEFAULT ''",
            "source": "TEXT NOT NULL DEFAULT ''",
            "enabled": "INTEGER NOT NULL DEFAULT 1",
        },
        "responses": {
            "score": "INTEGER",
            "comment": "TEXT NOT NULL DEFAULT ''",
            "scored_by": "INTEGER REFERENCES users(id)",
            "scored_at": "REAL",
            "question_text": "TEXT NOT NULL DEFAULT ''",
        },
    }

    with conn:
        conn.execute("BEGIN IMMEDIATE")

        for table, fields in migrations.items():
            columns = {
                row["name"]
                for row in conn.execute(
                    f"PRAGMA table_info({table})"
                )
            }

            for column, definition in fields.items():
                if column not in columns:
                    conn.execute(
                        f"ALTER TABLE {table} "
                        f"ADD COLUMN {column} {definition}"
                    )

        defaults = {
            "payment_instructions":
                "請先由管理員設定轉數快收款資料。",
            "payment_qr": "",
            "demo_video": "",
            "demo_title": "模擬面試示範影片",
            "demo_description":
                "觀看示範，了解模擬面試流程及作答方法。",
        }

        for key, value in defaults.items():
            conn.execute(
                """
                INSERT OR IGNORE INTO settings(key,value)
                VALUES (?,?)
                """,
                (key, value)
            )

       # ====================================================
        # IMPORT ORIGINAL FULL QUESTION BANK
        # ====================================================

        bank_import_key = "full_question_bank_import_v1"

        imported = conn.execute(
            """
            SELECT value
            FROM settings
            WHERE key=?
            """,
            (bank_import_key,)
        ).fetchone()

        if not imported:

            existing_questions = {
                (
                    row["section"],
                    row["question"].strip()
                )
                for row in conn.execute(
                    """
                    SELECT section, question
                    FROM questions
                    """
                ).fetchall()
            }

            added_count = 0

            for c in BANK:

                section = c.get("section", "").strip()
                question = c.get("question", "").strip()
                answer = c.get("answer", "").strip()

                follow = parse_follow(
                    c.get("follow", [])
                )

                framework = c.get("framework", "")
                published = c.get("published", "")
                source = c.get("source", "")

                if section not in SECTIONS:
                    continue

                if not question or not answer:
                    continue

                question_key = (section, question)

                if question_key in existing_questions:
                    continue

                conn.execute(
                    """
                    INSERT INTO questions(
                        section,
                        question,
                        answer,
                        follow,
                        framework,
                        published,
                        source,
                        enabled
                    )
                    VALUES (?,?,?,?,?,?,?,1)
                    """,
                    (
                        section,
                        question,
                        answer,
                        encode(follow),
                        framework,
                        published,
                        source
                    )
                )

                existing_questions.add(question_key)

                added_count += 1

            conn.execute(
                """
                INSERT OR REPLACE INTO settings(key,value)
                VALUES (?,?)
                """,
                (
                    bank_import_key,
                    encode({
                        "completed": datetime.now(HK).isoformat(),
                        "questions_added": added_count
                    })
                )
            )

            print(
                f"[QUESTION BANK] Successfully imported "
                f"{added_count} questions.",
                flush=True
            )

        # Create an administrator on a new installation only
        # when an administrator password has been configured.
        if ADMIN_PASSWORD and not one(
            "SELECT id FROM users WHERE name=?",
            (ADMIN_USER,)
        ):
            if len(ADMIN_PASSWORD) < 12:
                raise RuntimeError(
                    "ADMIN_PASSWORD must be at least 12 characters."
                )

            conn.execute(
                "INSERT INTO users(name,pwd) VALUES (?,?)",
                (
                    ADMIN_USER,
                    generate_password_hash(ADMIN_PASSWORD)
                )
            )

# ============================================================
# EMAIL DATABASE UPGRADE
# ============================================================

def initialize_email_database():
    conn = db()

    with conn:
        conn.execute("BEGIN IMMEDIATE")

        columns = {
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(users)"
            ).fetchall()
        }

        # Existing users initially have no linked email.
        if "email" not in columns:
            conn.execute(
                """
                ALTER TABLE users
                ADD COLUMN email TEXT
                """
            )

        if "email_verified" not in columns:
            conn.execute(
                """
                ALTER TABLE users
                ADD COLUMN email_verified
                INTEGER NOT NULL DEFAULT 0
                """
            )

        if "auth_version" not in columns:
            conn.execute(
                """
                ALTER TABLE users
                ADD COLUMN auth_version
                INTEGER NOT NULL DEFAULT 0
                """
            )

        conn.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS
            unique_registered_email
            ON users(email COLLATE NOCASE)
            WHERE email IS NOT NULL AND email != ''
            """
        )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS email_codes (
                id TEXT PRIMARY KEY,
                email TEXT NOT NULL,
                purpose TEXT NOT NULL,
                uid INTEGER REFERENCES users(id),
                code_hash TEXT NOT NULL,
                created REAL NOT NULL,
                expires REAL NOT NULL,
                attempts INTEGER NOT NULL DEFAULT 0,
                used INTEGER NOT NULL DEFAULT 0
            )
            """
        )

        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS
            email_codes_lookup
            ON email_codes(email, purpose, created)
            """
        )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS email_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL,
                created REAL NOT NULL
            )
            """
        )

        conn.execute(
            """
            CREATE INDEX IF NOT EXISTS
            email_requests_lookup
            ON email_requests(email, created)
            """
        )

        # Delete old verification records.
        conn.execute(
            """
            DELETE FROM email_codes
            WHERE expires < ?
            """,
            (time.time() - 86400,)
        )

        conn.execute(
            """
            DELETE FROM email_requests
            WHERE created < ?
            """,
            (time.time() - 86400,)
        )

    print(
        "[EMAIL] Email database initialized.",
        flush=True
    )
def repair_trials_once():
    """
    OPTION B:
    Restore unpaid users who have no interview record
    but were marked as having used their trial.
    """

    if setting(REPAIR_KEY):
        return

    conn = db()

    stamp = datetime.now(HK).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    backup_path = BACKUP_DIR / (
        f"before_trial_repair_{stamp}_{os.getpid()}.sqlite3"
    )

    backup = sqlite3.connect(backup_path)

    try:
        conn.backup(backup)
    finally:
        backup.close()

    with conn:
        conn.execute("BEGIN IMMEDIATE")

        if setting(REPAIR_KEY):
            return

        result = conn.execute(
            """
            UPDATE users
            SET trial_used=0

            WHERE trial_used=1

            AND NOT EXISTS (
                SELECT 1 FROM runs
                WHERE runs.uid=users.id
            )

            AND NOT EXISTS (
                SELECT 1 FROM orders
                WHERE orders.uid=users.id
                AND orders.paid=1
            )
            """
        )

        count = result.rowcount

        save_setting(
            REPAIR_KEY,
            encode({
                "completed": datetime.now(HK).isoformat(),
                "restored": count,
                "backup": backup_path.name,
            })
        )

    print(
        f"[FREE TRIAL REPAIR] Restored {count} accounts.",
        flush=True
    )


with app.app_context():
    initialize_database()
    initialize_email_database()
    repair_trials_once()


# ============================================================
# AUTHENTICATION AND PERMISSIONS
# ============================================================

def user():
    uid = session.get("uid")

    if uid is None:
        return None

    row = one(
        """
        SELECT *
        FROM users
        WHERE id=?
        """,
        (uid,)
    )

    if not row:
        session.clear()
        return None

    if session.get("auth_version") != row["auth_version"]:
        session.clear()
        return None

    return row


def login_user(row):
    session.clear()

    session["uid"] = row["id"]

    session["auth_version"] = row["auth_version"]


def require_user():
    u = user()

    if not u:
        abort(401, "請先登入。")

    return u


def is_admin(u):
    return bool(
        u and u["name"] == ADMIN_USER
    )


def require_admin():
    u = require_user()

    if not is_admin(u):
        abort(403, "沒有管理員權限。")

    return u


def paid(uid):
    return one(
        """
        SELECT 1 FROM orders
        WHERE uid=? AND paid=1 LIMIT 1
        """,
        (uid,)
    ) is not None


def trial_available(uid):
    row = one(
        "SELECT trial_used FROM users WHERE id=?",
        (uid,)
    )

    return bool(
        row and row["trial_used"] in (0, None)
    )


def get_run(uid):
    return one(
        "SELECT * FROM runs WHERE uid=?",
        (uid,)
    )


def elapsed(run):
    return max(
        0,
        time.time()
        - run["start"]
        + float(run["time_offset"] or 0)
    )


def finished(run):
    return bool(
        run["finished"]
        or elapsed(run) >= TOTAL
    )


def accessible_run():
    u = require_user()
    uid = u["id"]
    run = get_run(uid)

    if not run:
        return u, None

    # A consumed free trial may access its own interview.
    if paid(uid) or run["is_trial"] == 1:
        return u, run

    abort(403, "請購買練習通行證。")


def current_index(cards, passed):
    end = 0

    for index, card in enumerate(cards):
        end += card["seconds"]

        if passed < end:
            return index, end

    return None, end


def active_run():
    u, run = accessible_run()

    if not run or finished(run):
        abort(400, "面試已結束，請返回面試回顧。")

    if request.form.get("run_start") != str(run["start"]):
        abort(400, "面試記錄已更新，請重新整理頁面。")

    cards = json.loads(run["cards"])
    idx, end = current_index(cards, elapsed(run))

    submitted = request.form.get(
        "idx",
        type=int
    )

    if idx is None or idx != submitted:
        abort(400, "此題作答時間已結束。")

    return u, run, cards, idx, end


# ============================================================
# REQUEST PROTECTION
# ============================================================

@app.before_request
def check_requests():
    if request.method != "POST":
        return

    if request.endpoint == "webhook":
        return

    if request.endpoint == "admin_video_save":
        require_admin()

    elif (
        request.content_length is not None
        and request.content_length > FILE_LIMIT + 1024 * 1024
    ):
        abort(413)

    expected = session.get("csrf", "")
    given = request.form.get("csrf", "")

    if not expected or not secrets.compare_digest(
        expected.encode(),
        given.encode()
    ):
        abort(400, "表格已失效，請重新整理頁面。")


@app.after_request
def response_headers(response):
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "same-origin"

    return response


@app.template_filter("hktime")
def hktime(value):
    try:
        return datetime.fromtimestamp(
            float(value), HK
        ).strftime("%Y-%m-%d %H:%M")
    except (TypeError, ValueError, OverflowError):
        return "-"


# ============================================================
# WEBSITE DESIGN
# ============================================================

LAYOUT = """
<!doctype html>
<html lang="zh-HK">
<head>
<meta charset="utf-8">
<meta name="viewport"
      content="width=device-width,initial-scale=1">

<title>IO 面試練習室</title>

<style>
:root{
    --primary:#10665c;
    --dark:#123b38;
    --muted:#617873;
    --border:#d5e4df;
    --bg:#f2f7f5;
}

*{box-sizing:border-box}

body{
    margin:0;
    background:var(--bg);
    color:#193f3b;
    font:17px/1.7 system-ui,sans-serif;
}

main{
    max-width:920px;
    margin:auto;
    padding:20px;
}
/* ==========================================================
   NAVIGATION BAR
   ========================================================== */

nav{
    background:#103f3b;
    color:white;
    padding:14px 22px;
    box-shadow:0 3px 12px #103f3b20;
}

.nav-container{
    max-width:880px;
    margin:auto;
    display:flex;
    justify-content:space-between;
    align-items:center;
    gap:15px;
    flex-wrap:wrap;
}

.nav-brand{
    color:white;
    text-decoration:none;
    font-weight:800;
    font-size:20px;
    letter-spacing:.5px;
}

.nav-actions{
    display:flex;
    align-items:center;
    justify-content:flex-end;
    gap:15px;
    flex-wrap:wrap;
}

.nav-username{
    color:#d9eee9;
    font-size:15px;
    font-weight:500;
    overflow-wrap:anywhere;
}

.nav-link{
    color:white;
    text-decoration:none;
    font-weight:600;
    font-size:15px;
}

.nav-link:hover{
    color:#b9f5df;
    text-decoration:underline;
}

.nav-logout-form{
    display:inline-flex;
    align-items:center;
    margin:0;
    padding:0;
}

.nav-logout-button{
    background:#ffffff18;
    color:white;
    border:1px solid #ffffff65;
    padding:7px 16px;
    border-radius:8px;
    font-size:15px;
    font-weight:600;
    margin:0;
    cursor:pointer;
    transition:background .2s;
}

.nav-logout-button:hover{
    background:#b43d3d;
    border-color:#b43d3d;
}

@media(max-width:600px){

    nav{
        padding:12px 15px;
    }

    .nav-container{
        gap:12px;
    }

    .nav-brand{
        font-size:18px;
    }

    .nav-actions{
        gap:12px;
        justify-content:flex-start;
    }

    .nav-username{
        font-size:14px;
    }

    .nav-link{
        font-size:14px;
    }

    .nav-logout-button{
        padding:6px 12px;
        font-size:14px;
    }
}
}

h1,h2,h3{
    line-height:1.4;
    margin-top:0;
}

a{
    color:var(--primary);
    overflow-wrap:anywhere;
}

article{
    background:white;
    padding:23px;
    border:1px solid var(--border);
    border-radius:16px;
    margin:18px 0;
    box-shadow:0 4px 18px #163c3507;
}

.hero{
    background:linear-gradient(130deg,#103f3b,#16786a);
    color:white;
    padding:30px;
    border-radius:18px;
    margin:15px 0;
}

.hero small{color:#d9eee9}

.hero h1{font-size:30px}

button,.btn{
    background:var(--primary);
    color:white;
    border:0;
    border-radius:9px;
    padding:11px 18px;
    font:inherit;
    cursor:pointer;
    text-decoration:none;
    display:inline-block;
    margin:4px 2px;
}

button:hover,.btn:hover{
    background:#084d45;
}

button:disabled{
    opacity:.5;
    cursor:not-allowed;
}

.danger{background:#a43d3d}
.secondary{background:#506b67}

input,textarea,select{
    border:1px solid #bfd2cc;
    padding:11px;
    border-radius:8px;
    font:inherit;
    max-width:100%;
    background:white;
}

input:not([type=checkbox]):not([type=hidden]),
textarea{
    width:100%;
}

textarea{
    resize:vertical;
}

label{
    display:block;
    margin:12px 0;
}

small{
    color:var(--muted);
}

.notice{
    padding:15px;
    border-radius:10px;
    margin:15px 0;
    background:#e3f5ec;
    color:#166348;
}

.warning{
    background:#fff3d9;
    color:#80570c;
}

.price{
    color:var(--primary);
    font-size:28px;
    font-weight:bold;
}

.grid{
    display:grid;
    grid-template-columns:repeat(auto-fit,minmax(220px,1fr));
    gap:14px;
}

.stat{
    background:#e8f3ef;
    border-radius:12px;
    padding:16px;
    text-align:center;
}

.stat strong{
    font-size:24px;
    display:block;
}

video{
    display:block;
    width:100%;
    max-height:530px;
    border-radius:12px;
    background:#102927;
}

audio{
    width:100%;
    margin:10px 0;
}

.video-wrap{
    overflow:hidden;
    border-radius:12px;
    margin:14px 0;
}

.timer{
    position:sticky;
    top:8px;
    z-index:5;
    background:#103f3b;
    color:white;
    padding:15px;
    border-radius:12px;
    display:flex;
    justify-content:space-between;
    gap:10px;
    flex-wrap:wrap;
}

.timer b{
    font-size:21px;
}

details{
    background:#f0f7f4;
    border-radius:10px;
    margin:12px 0;
    padding:12px;
}

summary{
    cursor:pointer;
    font-weight:bold;
}

.pre{
    white-space:pre-wrap;
    overflow-wrap:anywhere;
}

table{
    width:100%;
    border-collapse:collapse;
    font-size:15px;
}

td,th{
    border:1px solid var(--border);
    padding:10px;
    text-align:left;
    vertical-align:top;
}

th{background:#e2f0eb}

.table-wrap{
    overflow-x:auto;
}

.inline{
    display:inline-block;
}

.qr{
    max-width:250px;
    width:100%;
    border-radius:12px;
}

.score{
    color:#14655d;
    font-weight:bold;
    font-size:20px;
}

footer{
    text-align:center;
    margin:35px 0;
    color:#637e77;
    font-size:13px;
}

@media(max-width:600px){
    main{padding:12px}
    article{padding:17px}
    .hero{padding:22px}
    .hero h1{font-size:25px}
    body{font-size:16px}
    h2{font-size:21px}
    .timer{font-size:14px}
}

</style>
</head>

<body>

<nav>
    <div class="nav-container">

        <a href="/" class="nav-brand">
            IO 面試練習室
        </a>

        {% if viewer %}

            <div class="nav-actions">

                <span class="nav-username">
                    👤 {{ viewer.name }}
                </span>

                <a href="/" class="nav-link">
                    首頁
                </a>

                {% if admin_access %}

                    <a href="/admin" class="nav-link">
                        ⚙️ 管理介面
                    </a>

                {% endif %}

                <form method="post"
                      action="/logout"
                      class="nav-logout-form"
                      onsubmit="return confirm('確定要登出嗎？')">

                    <input type="hidden"
                           name="csrf"
                           value="{{ csrf }}">

                    <button type="submit"
                            class="nav-logout-button">
                        登出
                    </button>

                </form>

            </div>

        {% else %}

            <a href="/" class="nav-link">
                登入 / 免費註冊
            </a>

        {% endif %}

    </div>
</nav>

<main>

{% macro token() %}
<input type="hidden" name="csrf" value="{{ csrf }}">
{% endmacro %}

{% macro action(path,label) %}
<form method="post" action="{{ path }}" class="inline">
    {{ token() }}
    <button>{{ label }}</button>
</form>
{% endmacro %}

{% for message in get_flashed_messages() %}
<div class="notice">{{ message }}</div>
{% endfor %}
"""

FOOTER = """
<footer>
IO 面試練習室 · 獨立備試工具<br>
並非香港入境事務處官方教材
</footer>
</main>
</body>
</html>
"""


def page(template, **values):
    csrf = session.setdefault(
        "csrf",
        secrets.token_urlsafe(32)
    )

    viewer = user()

    return render_template_string(
        LAYOUT + template + FOOTER,
        csrf=csrf,
        viewer=viewer,
        admin_access=is_admin(viewer),
        **values
    )


# ============================================================
# HOMEPAGE
# ============================================================

@app.get("/")
def home():
    u = user()

    run = get_run(u["id"]) if u else None

    unlocked = bool(u and paid(u["id"]))

    trial_left = bool(
        u and not unlocked and trial_available(u["id"])
    )

    trial_run = bool(
        run and run["is_trial"] and not unlocked
    )

    done = bool(run and finished(run))

    minutes = (
        max(0, math.ceil((TOTAL - elapsed(run)) / 60))
        if run else 0
    )

    pending = bool(
        u and one(
            """
            SELECT 1 FROM payment_proofs
            WHERE uid=? AND status='pending'
            LIMIT 1
            """,
            (u["id"],)
        )
    )

    video = setting("demo_video")

    return page("""
    <section class="hero">
        <h1>入境事務主任模擬面試</h1>

        <p>
            有系統地準備面試，
            練習組織答案及提升臨場表現。
        </p>

        <small>
            自我介紹 · 個人題 · 情景題 · 時事題 ·
            部門題 · 國情題
        </small>
    </section>

    <div class="grid">
        <div class="stat">
            <strong>9 題</strong>
            完整模擬面試
        </div>

        <div class="stat">
            <strong>28 分鐘</strong>
            限時作答
        </div>

        <div class="stat">
            <strong>6 大範疇</strong>
            全面練習
        </div>
    </div>

    {% if video %}
    <article>
        <h2>▶ {{ video_title }}</h2>

        <div class="video-wrap">
            <video
                controls
                playsinline
                preload="metadata"
                src="/demo-video?v={{ video }}">
                你的瀏覽器不支援影片播放。
            </video>
        </div>

        <p class="pre">{{ video_description }}</p>

        <small>
            觀看示範影片不會扣除免費試用次數。
        </small>
    </article>
    {% endif %}

    {% if not u %}

    <article>
        <h2>🎁 免費試用一次完整模擬面試</h2>

        <p>
            包括限時作答、思考框架、
            追問及參考答案。
        </p>

        <p class="price">
            HK${{ price }}
        </p>

        <p>
            一次付款，無限次重新抽題。
        </p>
    </article>

    <article>
        <h2>登入</h2>

        <form method="post" action="/account">

            {{ token() }}

            <label>
                電郵地址或用戶名稱

                <input
                    type="text"
                    name="name"
                    maxlength="254"
                    autocomplete="username"
                    placeholder="輸入電郵地址或用戶名稱"
                    required>
            </label>

            <label>
                密碼

                <input
                    type="password"
                    name="pwd"
                    maxlength="256"
                    autocomplete="current-password"
                    placeholder="輸入密碼"
                    required>
            </label>

            <button
                type="submit"
                name="op"
                value="login"
                style="width:100%">
                登入
            </button>

        </form>

        <p style="text-align:right">

            <a href="/forgot-password">
                忘記密碼？
            </a>

        </p>
    </article>

    <article>
        <h2>🎁 免費註冊</h2>

        <div class="notice">
            驗證電郵地址後，
            即可免費體驗一次完整模擬面試。
        </div>

        <form method="post" action="/email/request">

            {{ token() }}

            <input
                type="hidden"
                name="purpose"
                value="register">

            <label>
                電郵地址

                <input
                    type="email"
                    name="email"
                    maxlength="254"
                    autocomplete="email"
                    placeholder="example@gmail.com"
                    required>
            </label>

            <button
                type="submit"
                style="width:100%">
                發送電郵驗證碼
            </button>

        </form>

        <p>
            <small>
                系統將發送六位數驗證碼至你的電郵。
                完成驗證後即可設定用戶名稱及密碼。
            </small>
        </p>

       <small>
            電郵地址將用於帳戶驗證、登入及密碼重設，
            並透過第三方電郵服務發送驗證郵件。
        </small>

    </article>

    {% else %}

    <article>
        <h2>歡迎你，{{ u.name }}</h2>
        {% if not admin_access %}

            {% if u.email_verified and u.email %}

                <div class="notice">
                    ✅ 電郵地址已驗證
                    <br>
                    <small>{{ u.email }}</small>
                </div>

            {% else %}

                <div class="notice warning">
                    <b>尚未綁定電郵地址</b>

                    <p>
                        綁定電郵後，你可以使用電郵登入，
                        亦可以在忘記密碼時自行重設。
                    </p>

                    <a href="/link-email" class="btn">
                        📧 立即綁定電郵
                    </a>
                </div>

            {% endif %}

        {% endif %}

        {% if unlocked %}

            <div class="notice">
                ✅ 已開通無限次練習通行證
            </div>

            {% if run %}
                <p>
                    <a href="/practice" class="btn">
                        繼續練習／查看答案
                    </a>
                </p>
            {% endif %}

            <form method="post" action="/start"
                {% if run %}
                onsubmit="return confirm('開始新面試會取代上次練習，確定？')"
                {% endif %}>
                {{ token() }}
                <button>開始新模擬面試</button>
            </form>

        {% elif trial_left %}

            <div class="notice">
                🎁 你尚有一次免費模擬面試機會。
            </div>

            <p>
                開始後將自動計時，
                離開頁面期間亦會繼續計時。
            </p>

            {{ action('/start','▶ 開始免費試用面試') }}

        {% elif trial_run %}

            {% if done %}

                <div class="notice">
                    ✅ 免費模擬面試已完成。
                </div>

                <a class="btn" href="/practice">
                    查看面試回顧及參考答案
                </a>

            {% else %}

                <div class="notice warning">
                    ⏳ 免費面試進行中
                    · 剩餘約 {{ minutes }} 分鐘
                </div>

                <a class="btn" href="/practice">
                    ▶ 繼續免費模擬面試
                </a>

            {% endif %}

        {% else %}

            <div class="notice warning">
                免費試用已使用。
            </div>

        {% endif %}

        {% if not unlocked %}

            <hr>

            {% if pending %}

                <div class="notice">
                    付款證明已提交，等候管理員審核。
                </div>

            {% elif returned %}

                <div class="notice warning">
                    等候付款確認，請稍後重新整理。
                </div>

            {% endif %}

            <h3>升級至無限次練習</h3>

            <p class="price">HK${{ price }}</p>

            <a class="btn" href="/pay">
                購買練習通行證
            </a>

        {% endif %}

        <hr>

        {{ action('/logout','登出') }}

    </article>

    {% endif %}

    <article>
        <h3>練習功能</h3>

        <ul>
            <li>隨機抽取不同面試題目</li>
            <li>每題獨立倒數計時</li>
            <li>思考框架及延伸追問</li>
            <li>文字答案及自願錄音</li>
            <li>完成後查看參考答案</li>
            <li>管理員評分及評語</li>
        </ul>

        <small>
            本平台並非官方教材。
            你主動提交的文字答案及錄音會儲存於伺服器，
            供管理員批改及本人回顧。
        </small>
    </article>

    """,
        u=u,
        run=run,
        unlocked=unlocked,
        trial_left=trial_left,
        trial_run=trial_run,
        done=done,
        minutes=minutes,
        pending=pending,
        returned=request.args.get("returned"),
        price=f"{PRICE / 100:.2f}",
        video=video,
        video_title=setting("demo_title"),
        video_description=setting("demo_description")
    )

# ============================================================
# EMAIL VERIFICATION HELPERS
# ============================================================

EMAIL_PURPOSES = {
    "register": "註冊帳戶",
    "reset": "重設密碼",
    "link": "綁定電郵地址",
}


def normalize_email(raw):
    try:
        result = validate_email(
            (raw or "").strip(),
            check_deliverability=False,
            allow_smtputf8=False
        )

        return result.normalized.casefold()

    except EmailNotValidError:
        abort(400, "請輸入有效的電郵地址。")


def find_email_user(email):
    return one(
        """
        SELECT *
        FROM users
        WHERE email=? COLLATE NOCASE
        AND email_verified=1
        """,
        (email,)
    )


def verification_hash(challenge_id, purpose, email, code):
    message = encode([
        challenge_id,
        purpose,
        email,
        code
    ]).encode("utf-8")

    return hmac.new(
        APP_SECRET.encode("utf-8"),
        message,
        hashlib.sha256
    ).hexdigest()


# ============================================================
# GMAIL API EMAIL SENDING SERVICE
# ============================================================

class GmailServiceError(Exception):

    def __init__(self, reason):

        self.reason = reason

        super().__init__(reason)


# ============================================================
# GOOGLE AUTHENTICATION ERROR DIAGNOSTICS
# ============================================================

def gmail_auth_reason(error):

    allowed_reasons = {

        "invalid_client",
        "invalid_grant",
        "invalid_scope",
        "invalid_request",
        "unauthorized_client",
        "access_denied",
        "deleted_client",
        "temporarily_unavailable",
        "server_error",

    }

    for item in getattr(error, "args", ()):

        if isinstance(item, dict):

            reason = item.get("error")

            if (
                isinstance(reason, str)
                and reason in allowed_reasons
            ):

                return reason

        elif isinstance(item, str):

            reason = item.split(
                ":",
                1
            )[0].strip()

            if reason in allowed_reasons:

                return reason

    return "authentication_failed"


# ============================================================
# GMAIL API HTTP ERROR DIAGNOSTICS
# ============================================================

def gmail_http_reason(response):

    allowed_reasons = {

        "authError",
        "forbidden",
        "insufficientPermissions",
        "accessNotConfigured",
        "domainPolicy",
        "dailyLimitExceeded",
        "userRateLimitExceeded",
        "rateLimitExceeded",
        "backendError",
        "invalidArgument",
        "badRequest",
        "failedPrecondition",
        "quotaExceeded",
        "PERMISSION_DENIED",
        "UNAUTHENTICATED",
        "RESOURCE_EXHAUSTED",
        "INVALID_ARGUMENT",
        "SERVICE_DISABLED",
        "ACCESS_TOKEN_SCOPE_INSUFFICIENT",
        "UNAVAILABLE",

    }

    try:

        data = response.json()

        if not isinstance(data, dict):

            return "unknown"

        error_info = data.get(
            "error",
            {}
        )

        if not isinstance(error_info, dict):

            return "unknown"

        for key in ("errors", "details"):

            items = error_info.get(
                key,
                []
            )

            if not isinstance(items, list):

                continue

            for item in items:

                if not isinstance(item, dict):

                    continue

                reason = item.get("reason")

                if (
                    isinstance(reason, str)
                    and reason in allowed_reasons
                ):

                    return reason

        status = error_info.get("status")

        if (
            isinstance(status, str)
            and status in allowed_reasons
        ):

            return status

    except (
        ValueError,
        TypeError,
        AttributeError
    ):

        pass

    return "unknown"


# ============================================================
# SEND EMAIL THROUGH GMAIL API
# ============================================================

def send_gmail_message(
    recipient,
    subject,
    text_content,
    html_content
):

    if not EMAIL_ENABLED:

        app.logger.error(
            "[GMAIL ERROR] Configuration incomplete."
        )

        raise GmailServiceError(
            "configuration_missing"
        )

    try:

        # Validate recipient email address.

        recipient = validate_email(
            recipient,
            check_deliverability=False,
            allow_smtputf8=False
        ).normalized

        # Create Google OAuth credentials.

        credentials = Credentials(

            token=None,

            refresh_token=GOOGLE_REFRESH_TOKEN,

            token_uri=GMAIL_TOKEN_URI,

            client_id=GOOGLE_CLIENT_ID,

            client_secret=GOOGLE_CLIENT_SECRET,

            scopes=GMAIL_SCOPES,

        )

        # Create the email.

        message = EmailMessage(
            policy=SMTP
        )

        message["From"] = formataddr(
            (
                GMAIL_DISPLAY_NAME,
                GMAIL_SENDER
            )
        )

        message["To"] = recipient

        message["Subject"] = subject

        # Plain text email.

        message.set_content(
            text_content,
            charset="utf-8"
        )

        # HTML email.

        message.add_alternative(
            html_content,
            subtype="html",
            charset="utf-8"
        )

        # Encode the email for Gmail API.

        encoded_message = base64.urlsafe_b64encode(
            message.as_bytes()
        ).decode("ascii")

        # Automatically authenticate and send.

        with AuthorizedSession(
            credentials
        ) as client:

            response = client.post(

                GMAIL_SEND_ENDPOINT,

                json={
                    "raw": encoded_message
                },

                timeout=GMAIL_TIMEOUT,

            )

            if not response.ok:

                reason = gmail_http_reason(
                    response
                )

                app.logger.error(
                    "[GMAIL API ERROR] HTTP=%s Reason=%s",
                    response.status_code,
                    reason
                )

                raise GmailServiceError(
                    f"http_{response.status_code}_{reason}"
                )

            try:

                result = response.json()

            except ValueError:

                raise GmailServiceError(
                    "invalid_gmail_response"
                ) from None

            if (
                not isinstance(result, dict)
                or not result.get("id")
            ):

                raise GmailServiceError(
                    "submission_not_confirmed"
                )

        print(
            "[GMAIL SUCCESS] Gmail accepted the email.",
            flush=True
        )

        return True

    except GmailServiceError:

        raise

    except RefreshError as error:

        reason = gmail_auth_reason(
            error
        )

        app.logger.error(
            "[GMAIL AUTH ERROR] Reason=%s",
            reason
        )

        raise GmailServiceError(
            reason
        ) from None

    except requests.exceptions.Timeout:

        app.logger.error(
            "[GMAIL ERROR] Request timed out."
        )

        raise GmailServiceError(
            "timeout"
        ) from None

    except requests.exceptions.ConnectionError:

        app.logger.error(
            "[GMAIL ERROR] Connection failed."
        )

        raise GmailServiceError(
            "connection_failed"
        ) from None

    except TransportError:

        app.logger.error(
            "[GMAIL ERROR] Google transport failure."
        )

        raise GmailServiceError(
            "transport_error"
        ) from None

    except EmailNotValidError:

        app.logger.error(
            "[GMAIL ERROR] Invalid recipient format."
        )

        raise GmailServiceError(
            "invalid_recipient"
        ) from None

    except Exception as error:

        app.logger.error(
            "[GMAIL ERROR] Unexpected error type=%s",
            type(error).__name__
        )

        raise GmailServiceError(
            "unexpected_error"
        ) from None


# ============================================================
# AUTOMATIC SIX-DIGIT VERIFICATION EMAIL
# ============================================================

def send_verification_email(
    email,
    code,
    purpose
):

    if purpose not in EMAIL_PURPOSES:

        raise ValueError(
            "Invalid verification purpose."
        )

    if not re.fullmatch(
        r"[0-9]{6}",
        code
    ):

        raise ValueError(
            "Invalid verification code."
        )

    purpose_label = EMAIL_PURPOSES[purpose]

    expiry_minutes = EMAIL_CODE_EXPIRY // 60

    subject = (
        f"【IO 面試練習室】"
        f"{purpose_label}驗證碼"
    )

    # ========================================================
    # PLAIN TEXT EMAIL
    # ========================================================

    text_content = (
        "你好！\n\n"
        "多謝使用 IO 面試練習室。\n\n"
        f"你正在進行：{purpose_label}\n\n"
        f"你的六位數驗證碼為：{code}\n\n"
        f"驗證碼有效時間為{expiry_minutes}分鐘。\n\n"
        "請返回網站並輸入以上驗證碼。\n\n"
        "請勿向任何人提供此驗證碼。\n\n"
        "如果你沒有提出此要求，"
        "請忽略此電郵。\n\n"
        "IO 面試練習室\n"
        "入境事務主任模擬面試平台"
    )

    # ========================================================
    # PROFESSIONAL HTML EMAIL
    # ========================================================

    html_content = f"""
    <!doctype html>

    <html lang="zh-HK">

    <body style="
        margin:0;
        padding:24px;
        background:#f2f7f5;
        font-family:Arial,sans-serif;
    ">

    <div style="
        max-width:560px;
        margin:auto;
        background:white;
        border-radius:18px;
        overflow:hidden;
        border:1px solid #d5e4df;
    ">

        <div style="
            background:#103f3b;
            color:white;
            padding:28px;
            text-align:center;
        ">

            <h1 style="
                margin:0;
                font-size:25px;
            ">

                IO 面試練習室

            </h1>

            <p style="
                margin:8px 0 0;
                color:#d9eee9;
            ">

                入境事務主任模擬面試平台

            </p>

        </div>

        <div style="
            padding:28px;
            color:#193f3b;
            line-height:1.8;
        ">

            <h2 style="color:#10665c">

                {purpose_label}

            </h2>

            <p>你好！</p>

            <p>
                多謝使用 IO 面試練習室。
            </p>

            <p>
                請返回網站並輸入以下六位數驗證碼：
            </p>

            <div style="
                background:#e8f3ef;
                color:#10665c;
                border-radius:14px;
                padding:25px 10px;
                text-align:center;
                font-size:35px;
                font-weight:bold;
                letter-spacing:7px;
            ">

                {code}

            </div>

            <p style="
                text-align:center;
                color:#10665c;
                font-weight:bold;
            ">

                驗證碼將於{expiry_minutes}分鐘後失效

            </p>

            <div style="
                padding:15px;
                background:#fff5df;
                border-radius:10px;
                color:#755515;
                font-size:14px;
            ">

                <b>安全提示</b>

                <br><br>

                請勿向任何人提供此驗證碼，
                包括自稱平台職員的人士。

                <br><br>

                如果你沒有提出此要求，
                請忽略此電郵。

            </div>

            <hr style="
                margin:25px 0;
                border:0;
                border-top:1px solid #d5e4df;
            ">

            <p style="
                color:#617873;
                font-size:13px;
                text-align:center;
            ">

                IO 面試練習室

                <br>

                此電郵由系統自動發送

                <br>

                請勿直接回覆此電郵

                <br>

                本平台並非入境事務處官方教材

            </p>

        </div>

    </div>

    </body>

    </html>
    """

    return send_gmail_message(

        recipient=email,

        subject=subject,

        text_content=text_content,

        html_content=html_content,

    )


# ============================================================
# CREATE EMAIL VERIFICATION REQUEST
# ============================================================

def create_email_challenge(
    email,
    purpose,
    link_uid=None
):

    if purpose not in EMAIL_PURPOSES:

        abort(
            400,
            "驗證類型不正確。"
        )

    if not EMAIL_ENABLED:

        abort(
            503,
            "電郵服務暫時未能使用，請稍後再試。"
        )

    now = time.time()

    challenge_id = secrets.token_urlsafe(32)

    code = f"{secrets.randbelow(1000000):06d}"

    digest = verification_hash(
        challenge_id,
        purpose,
        email,
        code
    )

    eligible = False

    uid = None

    conn = db()

    # ========================================================
    # VALIDATE REQUEST AND CHECK RATE LIMITS
    # ========================================================

    with conn:

        conn.execute(
            "BEGIN IMMEDIATE"
        )

        conn.execute(
            """
            DELETE FROM email_requests
            WHERE created < ?
            """,
            (now - 86400,)
        )

        conn.execute(
            """
            DELETE FROM email_codes
            WHERE expires < ?
            """,
            (now - 86400,)
        )

        recent = one(
            """
            SELECT
                COUNT(*) AS n,
                MAX(created) AS latest
            FROM email_requests
            WHERE email=?
            AND created>?
            """,
            (
                email,
                now - 3600
            )
        )

        global_count = one(
            """
            SELECT COUNT(*) AS n
            FROM email_requests
            WHERE created>?
            """,
            (now - 3600,)
        )["n"]

        # Check request cooldown.

        if (
            recent["latest"] is not None
            and now - recent["latest"]
            < EMAIL_CODE_COOLDOWN
        ):

            remaining = math.ceil(

                EMAIL_CODE_COOLDOWN
                - (now - recent["latest"])

            )

            abort(
                429,
                f"請等待{remaining}秒後再次要求驗證碼。"
            )

        # Check individual hourly limit.

        if recent["n"] >= EMAIL_HOURLY_LIMIT:

            abort(
                429,
                "驗證碼要求次數過多，請稍後再試。"
            )

        # Check website hourly limit.

        if global_count >= EMAIL_GLOBAL_HOURLY_LIMIT:

            abort(
                429,
                "電郵服務繁忙，請稍後再試。"
            )

        # Record request.

        conn.execute(
            """
            INSERT INTO email_requests(
                email,
                created
            )
            VALUES (?,?)
            """,
            (
                email,
                now
            )
        )

        existing = find_email_user(
            email
        )

        # ====================================================
        # NEW USER REGISTRATION
        # ====================================================

        if purpose == "register":

            eligible = existing is None

        # ====================================================
        # FORGOTTEN PASSWORD
        # ====================================================

        elif purpose == "reset":

            if (
                existing
                and not is_admin(existing)
            ):

                uid = existing["id"]

                eligible = True

        # ====================================================
        # LINK EXISTING ACCOUNT EMAIL
        # ====================================================

        elif purpose == "link":

            current = require_user()

            if (
                current["id"] == link_uid
                and not current["email"]
                and not is_admin(current)
                and existing is None
            ):

                uid = current["id"]

                eligible = True

        # ====================================================
        # CREATE INACTIVE VERIFICATION RECORD
        # ====================================================

        if eligible:

            conn.execute(
                """
                INSERT INTO email_codes(
                    id,
                    email,
                    purpose,
                    uid,
                    code_hash,
                    created,
                    expires,
                    attempts,
                    used
                )
                VALUES (?,?,?,?,?,?,?,0,1)
                """,
                (
                    challenge_id,
                    email,
                    purpose,
                    uid,
                    digest,
                    now,
                    now + EMAIL_CODE_EXPIRY
                )
            )

    # ========================================================
    # SEND AUTOMATIC VERIFICATION EMAIL
    # ========================================================

    # Email is sent outside the database transaction.

    if eligible:

        print(
            f"[EMAIL] Automatic email requested. "
            f"Purpose={purpose}",
            flush=True
        )

        try:

            sent = send_verification_email(
                email,
                code,
                purpose
            )

            if not sent:

                raise GmailServiceError(
                    "submission_not_confirmed"
                )

        except Exception as error:

            reason = (
                error.reason
                if isinstance(
                    error,
                    GmailServiceError
                )
                else type(error).__name__
            )

            app.logger.error(
                "[EMAIL FAILED] Purpose=%s Reason=%s",
                purpose,
                reason
            )

            # Preserve a previously delivered verification
            # code belonging to the same browser, email,
            # operation and account, if still valid.

            previous_id = session.get(
                "email_challenge"
            )

            if previous_id:

                previous = one(
                    """
                    SELECT id
                    FROM email_codes
                    WHERE id=?
                    AND email=?
                    AND purpose=?
                    AND uid IS ?
                    AND used=0
                    AND expires>?
                    AND attempts<?
                    """,
                    (
                        previous_id,
                        email,
                        purpose,
                        uid,
                        time.time(),
                        EMAIL_MAX_ATTEMPTS
                    )
                )

                if previous:

                    challenge_id = previous["id"]

        else:

            # Activate only after Gmail accepts submission.

            with conn:

                conn.execute(
                    "BEGIN IMMEDIATE"
                )

                newer = one(
                    """
                    SELECT 1
                    FROM email_codes
                    WHERE email=?
                    AND purpose=?
                    AND created>?
                    LIMIT 1
                    """,
                    (
                        email,
                        purpose,
                        now
                    )
                )

                if not newer:

                    # Invalidate previously active codes.

                    conn.execute(
                        """
                        UPDATE email_codes
                        SET used=1
                        WHERE email=?
                        AND purpose=?
                        AND used=0
                        """,
                        (
                            email,
                            purpose
                        )
                    )

                    # Activate the new code.

                    conn.execute(
                        """
                        UPDATE email_codes
                        SET used=0
                        WHERE id=?
                        AND expires>?
                        """,
                        (
                            challenge_id,
                            time.time()
                        )
                    )

            print(
                f"[EMAIL SUCCESS] Gmail accepted "
                f"verification email. Purpose={purpose}",
                flush=True
            )

    else:

        print(
            f"[EMAIL SKIPPED] Request not eligible. "
            f"Purpose={purpose}",
            flush=True
        )

    # Never store the six-digit code in the browser.

    session["email_challenge"] = challenge_id

    session["email_purpose"] = purpose

    return challenge_id


# ============================================================
# REQUEST REGISTRATION / RESET / LINK CODE
# ============================================================

@app.post("/email/request")
def request_email_code():

    purpose = request.form.get(
        "purpose",
        ""
    ).strip()

    if purpose not in EMAIL_PURPOSES:

        abort(
            400,
            "操作不正確。"
        )

    email = normalize_email(
        request.form.get(
            "email",
            ""
        )
    )

    link_uid = None

    # ========================================================
    # EXISTING USER EMAIL LINKING
    # ========================================================

    if purpose == "link":

        current = require_user()

        if is_admin(current):

            abort(
                403,
                "管理員帳戶請使用獨立管理設定。"
            )

        if current["email"]:

            abort(
                400,
                "此帳戶已綁定電郵。"
            )

        password = request.form.get(
            "current_password",
            ""
        )

        if not check_password_hash(
            current["pwd"],
            password
        ):

            abort(
                400,
                "目前密碼不正確。"
            )

        link_uid = current["id"]

    elif user():

        abort(
            400,
            "請先登出目前帳戶。"
        )

    # ========================================================
    # AUTOMATIC EMAIL REQUEST
    # ========================================================

    create_email_challenge(
        email,
        purpose,
        link_uid
    )

    # Keep the public message generic to protect account
    # privacy, even when an account is not eligible.

    flash(
        "如電郵地址符合要求，系統會自動發送六位數驗證碼。"
        "請檢查收件箱及垃圾郵件。"
        "如未收到，請等待60秒後再試。"
    )

    return redirect(
        "/email/verify",
        303
    )
# ============================================================
# FORGOT PASSWORD PAGE
# ============================================================

@app.get("/forgot-password")
def forgot_password():
    if user():
        return redirect("/", 303)

    return page("""
    <article>
        <h1>忘記密碼？</h1>

        <p>
            請輸入註冊時使用的電郵地址，
            系統將向符合資格的帳戶發送驗證碼。
        </p>

        <form method="post" action="/email/request">

            {{ token() }}

            <input type="hidden"
                name="purpose"
                value="reset">

            <label>
                已註冊的電郵地址

                <input type="email"
                    name="email"
                    autocomplete="email"
                    maxlength="254"
                    placeholder="example@gmail.com"
                    required>
            </label>

            <button type="submit">
                發送驗證碼
            </button>
        </form>

        <p>
            <a href="/">← 返回登入頁面</a>
        </p>

        <small>
            驗證碼有效時間為10分鐘。
            未綁定電郵的舊帳戶請聯絡管理員。
        </small>
    </article>
    """)


# ============================================================
# VERIFY EMAIL PAGE
# ============================================================

@app.get("/email/verify")
def email_verify():
    purpose = session.get("email_purpose")

    challenge_id = session.get("email_challenge")

    if (
        not challenge_id
        or purpose not in EMAIL_PURPOSES
    ):
        return redirect("/", 303)

    if purpose == "link":
        require_user()

    return page("""
    <article>

        <h1>📧 電郵驗證</h1>

        <h3>{{ purpose_label }}</h3>

        <p>
            請查看電郵信箱，
            並輸入收到的六位數驗證碼。
        </p>

        <div class="notice">
            驗證碼有效時間為10分鐘。
        </div>

        <form method="post"
              action="/email/confirm">

            {{ token() }}

            <label>
                六位數驗證碼

                <input type="text"
                    name="code"
                    inputmode="numeric"
                    autocomplete="one-time-code"
                    pattern="[0-9]{6}"
                    maxlength="6"
                    placeholder="000000"
                    style="
                        font-size:28px;
                        letter-spacing:8px;
                        text-align:center;
                    "
                    required>
            </label>

            {% if purpose == 'register' %}

                <label>
                    用戶名稱

                    <input name="name"
                        minlength="3"
                        maxlength="40"
                        autocomplete="username"
                        required>
                </label>

            {% endif %}

            {% if purpose in ['register','reset'] %}

                <label>
                    {{ '設定密碼' if purpose=='register'
                       else '新密碼' }}

                    <input type="password"
                        name="pwd"
                        minlength="12"
                        maxlength="256"
                        autocomplete="new-password"
                        required>
                </label>

                <label>
                    確認密碼

                    <input type="password"
                        name="pwd2"
                        minlength="12"
                        maxlength="256"
                        autocomplete="new-password"
                        required>
                </label>

                <small>
                    密碼至少12個字元。
                </small>

            {% endif %}

            <p>
                <button type="submit">
                    {% if purpose=='register' %}
                        驗證並建立帳戶
                    {% elif purpose=='reset' %}
                        驗證並重設密碼
                    {% else %}
                        確認綁定電郵
                    {% endif %}
                </button>
            </p>
        </form>

        <hr>

        <p>沒有收到驗證碼？</p>

        <small>
            請檢查垃圾郵件，
            或等待60秒後重新申請。
        </small>

        {% if purpose=='reset' %}
            <p>
                <a href="/forgot-password">
                    重新申請驗證碼
                </a>
            </p>
        {% elif purpose=='link' %}
            <p>
                <a href="/link-email">
                    重新綁定電郵
                </a>
            </p>
        {% else %}
            <p>
                <a href="/">
                    返回首頁重新申請
                </a>
            </p>
        {% endif %}

    </article>
    """,
        purpose=purpose,
        purpose_label=EMAIL_PURPOSES[purpose]
    )


# ============================================================
# CONFIRM VERIFICATION CODE
# ============================================================

@app.post("/email/confirm")
def confirm_email():
    challenge_id = session.get(
        "email_challenge"
    )

    purpose = session.get(
        "email_purpose"
    )

    if (
        not challenge_id
        or purpose not in EMAIL_PURPOSES
    ):
        abort(400, "驗證要求已失效，請重新申請。")

    code = request.form.get(
        "code", ""
    ).strip()

    if not re.fullmatch(r"[0-9]{6}", code):
        abort(400, "請輸入六位數驗證碼。")

    password = ""
    name = ""

    if purpose in ("register", "reset"):
        password = request.form.get("pwd", "")

        confirm = request.form.get("pwd2", "")

        if not 12 <= len(password) <= 256:
            abort(400, "密碼須為12至256個字元。")

        if password != confirm:
            abort(400, "兩次輸入的密碼不一致。")

    if purpose == "register":
        name = request.form.get(
            "name", ""
        ).strip().casefold()

        if not re.fullmatch(r"[\w.-]{3,40}", name):
            abort(400, "用戶名稱須為3至40個字元。")

        if name == ADMIN_USER:
            abort(409, "此用戶名稱未能使用。")

    if purpose == "link":
        current = require_user()

        if is_admin(current):
            abort(403)

    elif user():
        abort(400, "請先登出目前帳戶。")

    now = time.time()

    success = False
    created_uid = None

    conn = db()

    try:
        with conn:
            conn.execute("BEGIN IMMEDIATE")

            row = one(
                """
                SELECT * FROM email_codes
                WHERE id=?
                AND purpose=?
                """,
                (challenge_id, purpose)
            )

            valid_record = bool(
                row
                and not row["used"]
                and row["expires"] > now
                and row["attempts"] < EMAIL_MAX_ATTEMPTS
            )

            if valid_record:
                expected_hash = verification_hash(
                    challenge_id,
                    purpose,
                    row["email"],
                    code
                )

                correct = hmac.compare_digest(
                    row["code_hash"],
                    expected_hash
                )

                if not correct:
                    conn.execute(
                        """
                        UPDATE email_codes
                        SET attempts=attempts+1,
                            used=CASE
                                WHEN attempts+1 >= ?
                                THEN 1
                                ELSE used
                            END
                        WHERE id=?
                        """,
                        (
                            EMAIL_MAX_ATTEMPTS,
                            challenge_id
                        )
                    )

                else:
                    email = row["email"]

                    if purpose == "register":
                        if (
                            find_email_user(email)
                            or one(
                                """
                                SELECT 1 FROM users
                                WHERE name=?
                                """,
                                (name,)
                            )
                        ):
                            abort(
                                409,
                                "此電郵或用戶名稱未能使用。"
                            )

                        result = conn.execute(
                            """
                            INSERT INTO users(
                                name,pwd,email,
                                email_verified,
                                trial_used,
                                auth_version
                            )
                            VALUES (?,?,?,1,0,0)
                            """,
                            (
                                name,
                                generate_password_hash(password),
                                email
                            )
                        )

                        created_uid = result.lastrowid

                        success = True

                    elif purpose == "reset":
                        account = one(
                            """
                            SELECT * FROM users
                            WHERE id=?
                            AND email=? COLLATE NOCASE
                            AND email_verified=1
                            """,
                            (row["uid"], email)
                        )

                        if account and not is_admin(account):
                            conn.execute(
                                """
                                UPDATE users
                                SET pwd=?,
                                    auth_version=auth_version+1
                                WHERE id=?
                                """,
                                (
                                    generate_password_hash(password),
                                    account["id"]
                                )
                            )

                            success = True

                    elif purpose == "link":
                        if current["id"] != row["uid"]:
                            abort(403, "帳戶不正確。")

                        result = conn.execute(
                            """
                            UPDATE users
                            SET email=?,
                                email_verified=1
                            WHERE id=?
                            AND (email IS NULL OR email='')
                            """,
                            (email, current["id"])
                        )

                        success = result.rowcount == 1

                    if success:
                        # Invalidate all pending codes for
                        # this email after successful verification.
                        conn.execute(
                            """
                            UPDATE email_codes
                            SET used=1
                            WHERE email=?
                            """,
                            (email,)
                        )

    except sqlite3.IntegrityError:
        abort(
            409,
            "此電郵或用戶名稱已被使用。"
        )

    # Handle incorrect codes outside the transaction
    # so the failed attempt is saved.
    if not success:
        flash(
            "驗證碼不正確、已過期或嘗試次數過多。"
            "請檢查後再試或重新申請。"
        )

        return redirect("/email/verify", 303)

    session.pop("email_challenge", None)
    session.pop("email_purpose", None)

    if purpose == "register":
        account = one(
            "SELECT * FROM users WHERE id=?",
            (created_uid,)
        )

        login_user(account)

        flash(
            "電郵驗證成功！"
            "帳戶已建立，你可以開始免費模擬面試。"
        )

    elif purpose == "reset":
        session.clear()

        flash(
            "密碼已成功重設，請使用新密碼登入。"
        )

    elif purpose == "link":
        flash("電郵地址已成功綁定。")

    return redirect("/", 303)


# ============================================================
# EXISTING USERS - LINK EMAIL
# ============================================================

@app.get("/link-email")
def link_email():
    current = require_user()

    if is_admin(current):
        abort(
            403,
            "管理員帳戶不使用公開電郵重設功能。"
        )

    if current["email"]:
        flash("此帳戶已綁定電郵地址。")
        return redirect("/", 303)

    return page("""
    <article>
        <h1>綁定電郵地址</h1>

        <p>
            綁定電郵後，你可以使用電郵登入，
            並在忘記密碼時自行重設。
        </p>

        <form method="post"
              action="/email/request">

            {{ token() }}

            <input type="hidden"
                name="purpose"
                value="link">

            <label>
                電郵地址

                <input type="email"
                    name="email"
                    maxlength="254"
                    autocomplete="email"
                    required>
            </label>

            <label>
                目前帳戶密碼

                <input type="password"
                    name="current_password"
                    maxlength="256"
                    autocomplete="current-password"
                    required>
            </label>

            <button type="submit">
                發送驗證碼
            </button>
        </form>

        <p>
            <a href="/">返回首頁</a>
        </p>
    </article>
    """)
# ============================================================
# LOGIN AND REGISTRATION
# ============================================================
# ============================================================
# LOGIN WITH EMAIL OR USERNAME
# ============================================================

@app.post("/account")
def account():
    identifier = request.form.get(
        "name", ""
    ).strip()

    password = request.form.get(
        "pwd", ""
    )

    operation = request.form.get(
        "op", ""
    )

    if operation != "login":
        abort(
            400,
            "請使用電郵驗證功能註冊新帳戶。"
        )

    if not identifier or not password:
        abort(
            400,
            "請輸入電郵地址或用戶名稱及密碼。"
        )

    if len(identifier) > 254 or len(password) > 256:
        abort(400, "登入資料格式不正確。")

    if "@" in identifier:
        email = normalize_email(identifier)

        row = find_email_user(email)

    else:
        name = identifier.casefold()

        row = one(
            """
            SELECT * FROM users
            WHERE name=?
            """,
            (name,)
        )

    if not row or not check_password_hash(
        row["pwd"],
        password
    ):
        abort(
            401,
            "電郵地址、用戶名稱或密碼不正確。"
        )

    login_user(row)

    return redirect("/", 303)

@app.post("/logout")
def logout():
    session.clear()
    return redirect("/", 303)


# ============================================================
# DEMONSTRATION VIDEO
# ============================================================

@app.get("/demo-video")
def demo_video():
    filename = setting("demo_video")

    if not filename:
        abort(404)

    return send_from_directory(
        VIDEO_DIR,
        filename,
        mimetype="video/mp4",
        conditional=True
    )


@app.get("/admin/video")
def admin_video():
    require_admin()

    return page("""
    <article>
        <h1>示範影片管理</h1>

        <p>
            <a href="/admin">← 返回管理介面</a>
        </p>

        {% if video %}

            <h2>現有示範影片</h2>

            <video controls playsinline
                preload="metadata"
                src="/demo-video?v={{ video }}">
            </video>

        {% else %}

            <div class="notice warning">
                尚未上載示範影片。
            </div>

        {% endif %}

        <form method="post"
              action="/admin/video/save"
              enctype="multipart/form-data">

            {{ token() }}

            <label>
                影片標題
                <input name="title"
                    maxlength="120"
                    value="{{ title }}"
                    required>
            </label>

            <label>
                影片介紹
                <textarea name="description"
                    rows="5"
                    maxlength="2000">{{ description }}</textarea>
            </label>

            <label>
                選擇示範影片（MP4）
                <input type="file"
                    name="video"
                    accept="video/mp4,.mp4"
                    {% if not video %}required{% endif %}>
            </label>

            <small>
                最大100MB。建議使用MP4格式。
                如只修改標題及介紹，毋須重新上載。
            </small>

            <p>
                <button type="submit">
                    儲存示範影片
                </button>
            </p>
        </form>

        {% if video %}

            <form method="post"
                  action="/admin/video/delete"
                  onsubmit="return confirm('確定移除示範影片？')">

                {{ token() }}

                <button class="danger">
                    移除示範影片
                </button>
            </form>

        {% endif %}

        <p>
            <a href="/">查看首頁效果</a>
        </p>
    </article>
    """,
        video=setting("demo_video"),
        title=setting("demo_title"),
        description=setting("demo_description")
    )


@app.post("/admin/video/save")
def admin_video_save():
    require_admin()

    title = request.form.get(
        "title", ""
    ).strip()[:120]

    description = request.form.get(
        "description", ""
    ).strip()[:2000]

    if not title:
        abort(400, "請填寫影片標題。")

    uploaded = request.files.get("video")

    new_filename = None
    new_path = None

    if uploaded and uploaded.filename:
        if Path(uploaded.filename).suffix.lower() != ".mp4":
            abort(400, "只接受MP4影片。")

        header = uploaded.stream.read(32)
        uploaded.stream.seek(0)

        if len(header) < 12 or header[4:8] != b"ftyp":
            abort(400, "未能識別MP4影片格式。")

        new_filename = (
            "demo_" + secrets.token_hex(16) + ".mp4"
        )

        new_path = VIDEO_DIR / new_filename

        try:
            total = 0

            with new_path.open("xb") as output:
                while True:
                    chunk = uploaded.stream.read(1024 * 1024)

                    if not chunk:
                        break

                    total += len(chunk)

                    if total > VIDEO_LIMIT:
                        abort(413)

                    output.write(chunk)

        except Exception:
            new_path.unlink(missing_ok=True)
            raise

    try:
        with db():
            db().execute("BEGIN IMMEDIATE")

            old_filename = setting("demo_video")

            if not new_filename and not old_filename:
                abort(400, "請先選擇示範影片。")

            save_setting("demo_title", title)

            save_setting(
                "demo_description",
                description
            )

            if new_filename:
                save_setting(
                    "demo_video",
                    new_filename
                )

    except Exception:
        if new_path:
            new_path.unlink(missing_ok=True)
        raise

    if new_filename and old_filename:
        try:
            old_path = VIDEO_DIR / Path(old_filename).name
            old_path.unlink(missing_ok=True)
        except OSError:
            app.logger.warning(
                "Unable to remove previous video."
            )

    flash("示範影片已成功更新。")

    return redirect("/admin/video", 303)


@app.post("/admin/video/delete")
def admin_video_delete():
    require_admin()

    with db():
        db().execute("BEGIN IMMEDIATE")
        previous = setting("demo_video")
        save_setting("demo_video", "")

    if previous:
        try:
            (VIDEO_DIR / Path(previous).name).unlink(
                missing_ok=True
            )
        except OSError:
            app.logger.warning(
                "Unable to remove old video file."
            )

    flash("示範影片已移除。")

    return redirect("/admin/video", 303)


# ============================================================
# QUESTION SELECTION
# ============================================================

def draw_interview():
    today = datetime.now(HK).date()

    rows = [
        dict(row)
        for row in all_rows(
            "SELECT * FROM questions WHERE enabled=1"
        )
    ]

    if EXTRA.exists():
        extra = json.loads(
            EXTRA.read_text(encoding="utf-8")
        )

        if not isinstance(extra, list):
            raise ValueError(
                "extra_questions.json must contain a list."
            )

        rows.extend(
            row for row in extra
            if isinstance(row, dict)
            and row.get("enabled", 1)
        )

    chosen = []

    for section, label, count, seconds in PLAN:
        pool = {}

        for row in rows:
            if row.get("section") != section:
                continue

            question = str(
                row.get("question") or ""
            ).strip()

            answer = str(
                row.get("answer") or ""
            ).strip()

            if not question or not answer:
                continue

            if section == "news":
                try:
                    published = date.fromisoformat(
                        row.get("published") or ""
                    )

                except (ValueError, TypeError):
                    continue

                age = (today - published).days

                if not 0 <= age <= 90:
                    continue

                if not str(
                    row.get("source") or ""
                ).startswith("https://"):
                    continue

            pool[question] = row

        if section == "news" and not pool:
            pool["fallback"] = {
                "section": "news",
                "question":
                    "請分享一宗過去九十日內嘅新聞，"
                    "並分析事件同入境工作嘅關係。",
                "answer":
                    "先交代日期、可靠來源及已核實事實，"
                    "再分析對市民及部門工作嘅影響，"
                    "最後提出個人建議。",
                "framework":
                    "日期及來源 → 事實 → 影響 → 建議",
                "follow": [
                    "你點確認新聞內容準確？",
                    "你嘅建議有咩限制？"
                ],
                "published": "",
                "source": ""
            }

        if len(pool) < count:
            raise ValueError(
                f"Not enough questions in {section}"
            )

        selected = random.sample(
            list(pool.values()),
            count
        )

        for row in selected:
            chosen.append({
                **row,
                "label": label,
                "seconds": seconds,
                "follow": parse_follow(
                    row.get("follow")
                ),
                "framework": row.get("framework") or "",
            })

    return chosen


# ============================================================
# START INTERVIEW - FIXED FREE TRIAL
# ============================================================

@app.post("/start")
def start():
    u = require_user()
    uid = u["id"]

    if not paid(uid) and not trial_available(uid):
        previous = get_run(uid)

        if previous and previous["is_trial"] == 1:
            return redirect("/practice", 303)

        return redirect("/pay", 303)

    # Generate questions before consuming a trial.
    try:
        cards = draw_interview()

        if len(cards) != QUESTION_COUNT:
            raise ValueError("Incomplete interview.")

        cards_json = encode(cards)

    except Exception:
        app.logger.exception(
            "Unable to generate interview."
        )

        abort(
            500,
            "未能建立面試，免費試用次數未被扣除。"
        )

    # Trial consumption and interview creation are atomic.
    with db():
        db().execute("BEGIN IMMEDIATE")

        is_trial = 0 if paid(uid) else 1

        if is_trial:
            result = db().execute(
                """
                UPDATE users
                SET trial_used=1
                WHERE id=?
                AND (
                    trial_used=0
                    OR trial_used IS NULL
                )
                """,
                (uid,)
            )

            if result.rowcount != 1:
                previous = get_run(uid)

                if previous and previous["is_trial"]:
                    return redirect("/practice", 303)

                return redirect("/pay", 303)

        db().execute(
            """
            INSERT INTO runs(
                uid,start,cards,finished,
                is_trial,skipped,time_offset
            )
            VALUES (?,?,?,0,?,'[]',0)

            ON CONFLICT(uid) DO UPDATE SET
                start=excluded.start,
                cards=excluded.cards,
                finished=0,
                is_trial=excluded.is_trial,
                skipped='[]',
                time_offset=0
            """,
            (
                uid,
                time.time(),
                cards_json,
                is_trial
            )
        )

    return redirect("/practice", 303)


# ============================================================
# INTERVIEW PAGE
# ============================================================

@app.get("/practice")
def practice():
    u, run = accessible_run()

    if not run:
        return redirect("/", 303)

    cards = json.loads(run["cards"])
    skipped = set(json.loads(run["skipped"] or "[]"))

    answers = {
        row["card_idx"]: dict(row)
        for row in all_rows(
            """
            SELECT * FROM responses
            WHERE uid=? AND run_start=?
            """,
            (u["id"], run["start"])
        )
    }

    passed = elapsed(run)

    if run["finished"] or passed >= TOTAL:
        return page("""
        <h1>面試回顧</h1>

        <article>
            <p>
                已完成本次模擬面試。
                以下參考答案並非官方評分準則。
            </p>
        </article>

        {% for c in cards %}

            {% set idx = loop.index0 %}
            {% set response = answers.get(idx) %}

            <article>
                <small>
                    第 {{ loop.index }} 題 · {{ c.label }}

                    {% if idx in skipped %}
                        · 已跳過
                    {% endif %}
                </small>

                <h2>{{ c.question }}</h2>

                <details>
                    <summary>📖 思考框架</summary>
                    <p class="pre">
                        {{ c.framework or '此題尚未設定框架。' }}
                    </p>
                </details>

                <h3>參考答案</h3>

                <p class="pre">{{ c.answer }}</p>

                {% if c.follow %}
                    <h3>延伸追問</h3>

                    <ul>
                    {% for f in c.follow %}
                        <li>{{ f }}</li>
                    {% endfor %}
                    </ul>
                {% endif %}

                {% if response %}

                    <hr>

                    <h3>你的答案</h3>

                    <p class="pre">{{ response.text }}</p>

                    {% if response.audio_file %}
                        <audio controls
                            src="/audio/{{ response.id }}">
                        </audio>
                    {% endif %}

                    {% if response.score is not none %}
                        <p class="score">
                            管理員評分：
                            {{ response.score }} / 100
                        </p>
                    {% else %}
                        <small>尚未評分</small>
                    {% endif %}

                    {% if response.comment %}
                        <p class="pre">
                            評語：{{ response.comment }}
                        </p>
                    {% endif %}

                {% endif %}

                {% if c.source and c.source.startswith('https://') %}
                    <a href="{{ c.source }}"
                       target="_blank"
                       rel="noopener noreferrer">
                        參考來源 · {{ c.published }}
                    </a>
                {% endif %}
            </article>

        {% endfor %}

        <article>
            {% if unlocked %}
                {{ action('/start','重新抽題') }}
            {% else %}
                <p>免費試用已完成。</p>

                <a class="btn" href="/pay">
                    購買無限次練習通行證
                </a>
            {% endif %}

            <a href="/" class="btn secondary">
                返回首頁
            </a>
        </article>
        """,
            cards=cards,
            answers=answers,
            skipped=skipped,
            unlocked=paid(u["id"])
        )

    idx, end = current_index(cards, passed)

    if idx is None:
        return redirect("/practice", 303)

    card = cards[idx]

    response = answers.get(idx, {})

    return page("""
    <div class="timer">
        <span>
            第 {{ idx + 1 }} / {{ n }} 題
            · {{ card.label }}
        </span>

        <span>
            本題 <b id="slot"></b>
        </span>

        <span>
            全場 <b id="total"></b>
        </span>
    </div>

    <article>
        <small>
            {{ '免費試用' if trial else '已付款練習' }}
        </small>

        <h1>{{ card.question }}</h1>

        <details>
            <summary>📖 睇思考框架</summary>

            <p class="pre">{{ card.framework or '此題尚未設定框架。' }}</p>
        </details>

        <details>
            <summary>展開延伸追問</summary>

            <ul>
                {% for f in card.follow %}
                    <li>{{ f }}</li>
                {% endfor %}
            </ul>
        </details>

        <small>
            時間到會自動轉題。請在倒數結束前儲存答案。
        </small>
    </article>

    <article>
        <h2>你的文字答案</h2>

        <form method="post" action="/response">
            {{ token() }}

            <input type="hidden" name="idx" value="{{ idx }}">
            <input type="hidden" name="run_start"
                   value="{{ run.start }}">

            <textarea name="text" rows="7"
                maxlength="10000"
                placeholder="輸入你的答案…">{{ response.get('text','') }}</textarea>

            <button>儲存文字答案</button>
        </form>
    </article>

    <article>
        <h2>🎤 錄音作答</h2>

        <p>
            <button type="button" id="record">
                開始錄音
            </button>

            <button type="button"
                    id="stop"
                    class="danger"
                    disabled>
                停止錄音
            </button>
        </p>

        <p id="record-status">
            錄音為自願功能，須允許麥克風權限。
        </p>

        <audio id="preview" controls hidden></audio>

        <form method="post"
              action="/response/audio"
              enctype="multipart/form-data">

            {{ token() }}

            <input type="hidden" name="idx" value="{{ idx }}">

            <input type="hidden" name="run_start"
                   value="{{ run.start }}">

            <input type="file" name="audio"
                id="audio-file"
                accept="audio/*"
                required>

            <button>上載錄音</button>
        </form>

        <small>
            錄音上限15MB。請於本題結束前完成上載。
        </small>

        {% if response.get('audio_file') %}

            <p>已儲存錄音：</p>

            <audio controls
                src="/audio/{{ response.id }}">
            </audio>

        {% endif %}
    </article>

    <article>
        <form method="post"
              action="/skip"
              class="inline">

            {{ token() }}

            <input type="hidden" name="idx" value="{{ idx }}">

            <input type="hidden" name="run_start"
                   value="{{ run.start }}">

            <button class="secondary">
                跳過此題
            </button>
        </form>

        <form method="post"
              action="/finish"
              class="inline"
              onsubmit="return confirm('確定提早結束面試並查看答案？')">

            {{ token() }}

            <input type="hidden" name="run_start"
                   value="{{ run.start }}">

            <button class="danger">
                提早結束面試
            </button>
        </form>
    </article>

    <script>
    const started = Date.now();
    const slotSeconds = {{ left }};
    const totalSeconds = {{ remaining }};

    let submitting = false;

    document.querySelectorAll('form').forEach(form=>{
        form.addEventListener('submit',event=>{
            if(!event.defaultPrevented){
                submitting = true;
            }
        });
    });

    function formatSeconds(n){
        n = Math.max(0,n);

        return Math.floor(n/60)
            + ':'
            + String(n%60).padStart(2,'0');
    }

    function tick(){
        const passed = Math.floor(
            (Date.now()-started)/1000
        );

        const left = slotSeconds-passed;

        document.getElementById('slot').textContent =
            formatSeconds(left);

        document.getElementById('total').textContent =
            formatSeconds(totalSeconds-passed);

        if(left <= 15){
            document.getElementById('slot').style.color =
                '#ffcb80';
        }

        if(left <= 0 && !submitting){
            window.location.reload();
        }
    }

    tick();

    setInterval(tick,500);

    const recordButton = document.getElementById('record');
    const stopButton = document.getElementById('stop');
    const audioInput = document.getElementById('audio-file');
    const preview = document.getElementById('preview');
    const status = document.getElementById('record-status');

    let recorder;
    let stream;
    let chunks = [];
    let previewUrl;

    if(!navigator.mediaDevices || !window.MediaRecorder){
        recordButton.disabled = true;

        status.textContent =
            '此瀏覽器不支援即時錄音，可以直接選擇音訊檔案。';
    }

    recordButton.addEventListener('click', async ()=>{
        recordButton.disabled = true;

        try{
            stream = await navigator.mediaDevices.getUserMedia({
                audio:true
            });

            chunks = [];

            recorder = new MediaRecorder(stream);

            recorder.ondataavailable = event=>{
                if(event.data.size){
                    chunks.push(event.data);
                }
            };

            recorder.onstop = ()=>{
                stream.getTracks().forEach(t=>t.stop());

                const type = recorder.mimeType || 'audio/webm';

                const blob = new Blob(chunks,{type});

                if(previewUrl){
                    URL.revokeObjectURL(previewUrl);
                }

                previewUrl = URL.createObjectURL(blob);

                preview.src = previewUrl;
                preview.hidden = false;

                const extension =
                    type.includes('mp4') ? 'm4a' :
                    type.includes('ogg') ? 'ogg' : 'webm';

                try{
                    const file = new File(
                        [blob],
                        'recording.'+extension,
                        {type}
                    );

                    const transfer = new DataTransfer();

                    transfer.items.add(file);

                    audioInput.files = transfer.files;

                    status.textContent =
                        '錄音完成，請按「上載錄音」儲存。';

                }catch(error){
                    status.textContent =
                        '未能自動選取錄音，請使用手動上載。';
                }

                recordButton.disabled = false;
                stopButton.disabled = true;
            };

            recorder.start();

            stopButton.disabled = false;

            status.textContent = '🔴 錄音中…';

        }catch(error){
            if(stream){
                stream.getTracks().forEach(t=>t.stop());
            }

            recordButton.disabled = false;

            status.textContent =
                '未能啟用麥克風，請檢查瀏覽器權限。';
        }
    });

    stopButton.addEventListener('click',()=>{
        if(recorder && recorder.state==='recording'){
            stopButton.disabled = true;
            recorder.stop();
        }
    });

    window.addEventListener('pagehide',()=>{
        if(stream){
            stream.getTracks().forEach(t=>t.stop());
        }
    });
    </script>
    """,
        card=card,
        response=response,
        idx=idx,
        n=len(cards),
        run=run,
        trial=bool(run["is_trial"]),
        left=math.ceil(end - passed),
        remaining=math.ceil(TOTAL - passed)
    )


# ============================================================
# SAVE ANSWERS
# ============================================================

@app.post("/response")
def save_text():
    with db():
        db().execute("BEGIN IMMEDIATE")

        u, run, cards, idx, end = active_run()

        text = request.form.get(
            "text", ""
        ).strip()[:10000]

        db().execute(
            """
            INSERT INTO responses(
                uid,run_start,card_idx,
                text,updated,question_text
            )
            VALUES (?,?,?,?,?,?)

            ON CONFLICT(uid,run_start,card_idx)
            DO UPDATE SET
                text=excluded.text,
                updated=excluded.updated,
                question_text=excluded.question_text
            """,
            (
                u["id"],
                run["start"],
                idx,
                text,
                time.time(),
                cards[idx]["question"]
            )
        )

    flash("文字答案已儲存。")

    return redirect("/practice", 303)


def save_upload(upload, folder, allowed):
    if not upload or not upload.filename:
        abort(400, "請選擇檔案。")

    mime = (upload.mimetype or "").split(";")[0].lower()

    if mime not in allowed:
        abort(400, "不支援此檔案格式。")

    data = upload.stream.read(FILE_LIMIT + 1)

    if not data:
        abort(400, "檔案沒有內容。")

    if len(data) > FILE_LIMIT:
        abort(413)

    if mime == "image/png" and not data.startswith(
        b"\x89PNG\r\n\x1a\n"
    ):
        abort(400, "PNG圖片格式不正確。")

    if mime == "image/jpeg" and not data.startswith(
        b"\xff\xd8\xff"
    ):
        abort(400, "JPEG圖片格式不正確。")

    if mime == "application/pdf" and not data.startswith(
        b"%PDF-"
    ):
        abort(400, "PDF檔案格式不正確。")

    folder.mkdir(parents=True, exist_ok=True)

    filename = (
        secrets.token_hex(20)
        + "."
        + allowed[mime]
    )

    (folder / filename).write_bytes(data)

    return filename, mime


@app.post("/response/audio")
def save_audio():
    u, run, cards, idx, end = active_run()

    folder = AUDIO_DIR / str(u["id"])

    filename, mime = save_upload(
        request.files.get("audio"),
        folder,
        {
            "audio/webm": "webm",
            "audio/ogg": "ogg",
            "audio/mp4": "m4a",
            "audio/x-m4a": "m4a",
            "audio/mpeg": "mp3",
            "audio/wav": "wav",
            "audio/x-wav": "wav",
        }
    )

    try:
        with db():
            db().execute("BEGIN IMMEDIATE")

            u, run, cards, idx, end = active_run()

            db().execute(
                """
                INSERT INTO responses(
                    uid,run_start,card_idx,
                    audio_file,updated,question_text
                )
                VALUES (?,?,?,?,?,?)

                ON CONFLICT(uid,run_start,card_idx)
                DO UPDATE SET
                    audio_file=excluded.audio_file,
                    updated=excluded.updated,
                    question_text=excluded.question_text
                """,
                (
                    u["id"],
                    run["start"],
                    idx,
                    filename,
                    time.time(),
                    cards[idx]["question"]
                )
            )

    except Exception:
        (folder / filename).unlink(missing_ok=True)
        raise

    flash("錄音已成功上載。")

    return redirect("/practice", 303)


@app.get("/audio/<int:rid>")
def play_audio(rid):
    u = require_user()

    row = one(
        "SELECT * FROM responses WHERE id=?",
        (rid,)
    )

    if not row or not row["audio_file"]:
        abort(404)

    if row["uid"] != u["id"] and not is_admin(u):
        abort(403)

    return send_from_directory(
        AUDIO_DIR / str(row["uid"]),
        row["audio_file"],
        conditional=True
    )


# ============================================================
# SKIP AND FINISH
# ============================================================

@app.post("/skip")
def skip():
    with db():
        db().execute("BEGIN IMMEDIATE")

        u, run, cards, idx, end = active_run()

        skipped = set(
            json.loads(run["skipped"] or "[]")
        )

        skipped.add(idx)

        # Never modify run.start.
        # Saved responses remain associated with this interview.
        new_offset = max(
            float(run["time_offset"] or 0),
            end - (time.time() - run["start"])
        )

        db().execute(
            """
            UPDATE runs
            SET skipped=?,
                time_offset=?,
                finished=?
            WHERE uid=? AND start=?
            """,
            (
                encode(sorted(skipped)),
                new_offset,
                int(idx == len(cards) - 1),
                u["id"],
                run["start"]
            )
        )

    return redirect("/practice", 303)


@app.post("/finish")
def finish():
    u, run = accessible_run()

    if not run:
        return redirect("/", 303)

    if request.form.get("run_start") != str(run["start"]):
        abort(400, "面試記錄已更新。")

    with db():
        db().execute(
            """
            UPDATE runs
            SET finished=1
            WHERE uid=? AND start=?
            """,
            (u["id"], run["start"])
        )

    return redirect("/practice", 303)


# ============================================================
# PAYMENT PAGE
# ============================================================

@app.get("/pay")
def pay_page():
    u = require_user()

    if paid(u["id"]):
        return redirect("/", 303)

    proofs = all_rows(
        """
        SELECT * FROM payment_proofs
        WHERE uid=?
        ORDER BY created DESC
        """,
        (u["id"],)
    )

    return page("""
    <h1>購買練習通行證</h1>

    <article>
        <h2>無限次模擬面試</h2>

        <p class="price">
            HK${{ price }}
        </p>

        <p>一次付款，無限次重新抽題。</p>

        {% if stripe_enabled %}
            {{ action('/buy','信用卡付款') }}
        {% endif %}
    </article>

    <article>
        <h2>轉數快 FPS</h2>

        <p class="pre">{{ instructions }}</p>

        {% if qr %}
            <img src="/payment-qr"
                 class="qr"
                 alt="付款QR Code">
        {% endif %}
    </article>

    <article>
        <h2>上載付款證明</h2>

        <form method="post"
              action="/pay/proof"
              enctype="multipart/form-data">

            {{ token() }}

            <label>
                付款證明（PNG、JPG或PDF）
                <input type="file"
                    name="proof"
                    accept="image/png,image/jpeg,application/pdf"
                    required>
            </label>

            <label>
                備註
                <input name="note" maxlength="200">
            </label>

            <button>提交付款證明</button>
        </form>
    </article>

    {% for p in proofs %}
        <article>
            <p>提交時間：{{ p.created|hktime }}</p>

            <p>
                狀態：
                {% if p.status=='approved' %}
                    已批准
                {% elif p.status=='rejected' %}
                    已拒絕
                {% else %}
                    等候審核
                {% endif %}
            </p>

            <a href="/pay/proof/{{ p.id }}"
               target="_blank">
                查看付款證明
            </a>
        </article>
    {% endfor %}

    <a href="/">返回首頁</a>
    """,
        price=f"{PRICE / 100:.2f}",
        stripe_enabled=STRIPE_ENABLED,
        instructions=setting("payment_instructions"),
        qr=setting("payment_qr"),
        proofs=proofs
    )


@app.get("/payment-qr")
def payment_qr():
    filename = setting("payment_qr")

    if not filename:
        abort(404)

    return send_from_directory(
        QR_DIR,
        filename
    )


@app.post("/pay/proof")
def upload_proof():
    u = require_user()

    if paid(u["id"]):
        return redirect("/", 303)

    upload = request.files.get("proof")

    folder = PROOF_DIR / str(u["id"])

    filename, mime = save_upload(
        upload,
        folder,
        {
            "image/png": "png",
            "image/jpeg": "jpg",
            "application/pdf": "pdf"
        }
    )

    note = request.form.get(
        "note", ""
    ).strip()[:200]

    with db():
        db().execute(
            """
            INSERT INTO payment_proofs(
                uid,filename,original_name,mime,
                amount,note,status,created
            )
            VALUES (?,?,?,?,?,?,'pending',?)
            """,
            (
                u["id"],
                filename,
                upload.filename[:200],
                mime,
                PRICE,
                note,
                time.time()
            )
        )

    flash("付款證明已提交，請等候管理員審核。")

    return redirect("/pay", 303)


@app.get("/pay/proof/<int:pid>")
def proof_view(pid):
    u = require_user()

    row = one(
        "SELECT * FROM payment_proofs WHERE id=?",
        (pid,)
    )

    if not row:
        abort(404)

    if row["uid"] != u["id"] and not is_admin(u):
        abort(403)

    return send_from_directory(
        PROOF_DIR / str(row["uid"]),
        row["filename"],
        as_attachment=row["mime"] not in (
            "image/jpeg",
            "image/png"
        )
    )


# ============================================================
# STRIPE CHECKOUT
# ============================================================

@app.post("/buy")
def buy():
    u = require_user()

    if paid(u["id"]):
        return redirect("/", 303)

    if not STRIPE_ENABLED:
        abort(400, "信用卡付款暫未開通。")

    ref = secrets.token_hex(20)

    with db():
        db().execute(
            """
            INSERT INTO orders(ref,uid,amount)
            VALUES (?,?,?)
            """,
            (ref, u["id"], PRICE)
        )

    try:
        checkout = stripe.checkout.Session.create(
            mode="payment",
            payment_method_types=["card"],
            client_reference_id=ref,
            line_items=[
                {
                    "quantity": 1,
                    "price_data": {
                        "currency": "hkd",
                        "unit_amount": PRICE,
                        "product_data": {
                            "name": "IO 模擬面試練習通行證"
                        }
                    }
                }
            ],
            success_url=BASE + "/?returned=1",
            cancel_url=BASE + "/pay",
            idempotency_key=ref
        )

        with db():
            db().execute(
                """
                UPDATE orders
                SET checkout=?
                WHERE ref=?
                """,
                (checkout.id, ref)
            )

        return redirect(checkout.url, 303)

    except Exception:
        app.logger.exception(
            "Stripe checkout failed."
        )

        flash("信用卡付款暫時未能使用。")

        return redirect("/pay", 303)


@app.post("/stripe/webhook")
def webhook():
    if not STRIPE_ENABLED:
        return "", 503

    try:
        event = stripe.Webhook.construct_event(
            request.get_data(),
            request.headers.get("Stripe-Signature", ""),
            WEBHOOK_SECRET
        )

    except (ValueError, stripe.SignatureVerificationError):
        return "Invalid webhook", 400

    if event["type"] != "checkout.session.completed":
        return "", 200

    if event["livemode"] != LIVE:
        return "", 200

    checkout = event["data"]["object"]

    if (
        checkout["mode"] != "payment"
        or checkout["payment_status"] != "paid"
        or checkout["currency"] != "hkd"
    ):
        return "", 200

    order = one(
        "SELECT * FROM orders WHERE ref=?",
        (checkout["client_reference_id"],)
    )

    if not order:
        return "", 200

    if not order["checkout"]:
        return "Pending", 503

    if (
        order["checkout"] != checkout["id"]
        or order["amount"] != checkout["amount_total"]
    ):
        return "Mismatch", 400

    with db():
        db().execute(
            """
            UPDATE orders
            SET paid=1
            WHERE ref=? AND paid=0
            """,
            (order["ref"],)
        )

    return "", 200


# ============================================================
# ADMIN DASHBOARD
# ============================================================
# ============================================================
# ADMIN GMAIL CONNECTION TEST
# ============================================================

@app.post("/admin/test-email")
def admin_test_email():
    require_admin()

    if not EMAIL_ENABLED:
        flash(
            "Gmail API設定未完成，"
            "請檢查Render環境變數。"
        )

        return redirect("/admin", 303)

    now = time.time()

    with db():
        db().execute("BEGIN IMMEDIATE")

        last_test = float(
            setting("last_gmail_test", "0")
        )

        if now - last_test < 60:
            flash("請等待60秒後再次測試。")

            return redirect("/admin", 303)

        save_setting(
            "last_gmail_test",
            str(now)
        )

    try:
        send_gmail_message(
            recipient=GMAIL_SENDER,

            subject="【IO 面試練習室】Gmail API連接測試",

            text_content=(
                "Gmail API測試郵件。\n\n"
                "如你收到此電郵，代表平台已成功"
                "透過Gmail API提交測試郵件。"
            ),

            html_content="""
            <div style="
                background:#edf7f3;
                padding:30px;
                border-radius:15px;
                font-family:Arial,sans-serif;
            ">

                <h2 style="color:#10665c">
                    IO 面試練習室
                </h2>

                <h3>✅ Gmail API 測試成功</h3>

                <p>
                    你已收到平台發出的測試郵件。
                </p>

                <p>
                    下一步可以測試新用戶註冊及密碼重設。
                </p>

            </div>
            """
        )

        flash(
            "✅ Gmail已接受測試郵件，"
            "請檢查你的收件箱及垃圾郵件。"
        )

    except Exception as error:
        app.logger.error(
            "Gmail test failed. Error type: %s",
            type(error).__name__
        )

        flash(
            "❌ Gmail發送失敗。"
            "請檢查API設定及Google授權狀態。"
        )

    return redirect("/admin", 303)
@app.get("/admin")
def admin():
    require_admin()

    rows = all_rows(
        """
        SELECT * FROM users ORDER BY id
        """
    )

    users = []

    for row in rows:
        run = get_run(row["id"])

        if paid(row["id"]):
            status = "已付款"

        elif trial_available(row["id"]):
            status = "免費試用未使用"

        elif run and run["is_trial"]:
            status = (
                "免費試用已完成"
                if finished(run)
                else "免費試用進行中"
            )

        else:
            status = "免費試用已使用"

        users.append({
            "id": row["id"],
            "name": row["name"],
            "status": status
        })

    orders = all_rows(
        """
        SELECT * FROM orders
        ORDER BY rowid DESC LIMIT 100
        """
    )

    question_count = one(
        "SELECT COUNT(*) AS n FROM questions"
    )["n"]

    pending_count = one(
        """
        SELECT COUNT(*) AS n
        FROM payment_proofs
        WHERE status='pending'
        """
    )["n"]

    return page("""
    <h1>管理員控制台</h1>

    <div class="grid">
        <div class="stat">
            <strong>{{ users|length }}</strong>
            註冊用戶
        </div>

        <div class="stat">
            <strong>{{ question_count }}</strong>
            題庫數量
        </div>

        <div class="stat">
            <strong>{{ pending_count }}</strong>
            待審核付款
        </div>
    </div>
<article>

        <h2>📧 電郵服務管理</h2>

        <p>
            電郵服務供應商：Google Gmail API
        </p>

        <div class="notice">
            支援新用戶註冊驗證、
            電郵地址綁定及忘記密碼功能。
        </div>

        <form method="post"
              action="/admin/test-email">

            {{ token() }}

            <button type="submit">
                📧 發送測試電郵
            </button>

        </form>

        <small>
            測試電郵將發送至你的管理員寄件信箱。
        </small>

    </article>
    <article>
        <h2>管理功能</h2>

        <p>
            <a href="/admin/video" class="btn">
                🎬 示範影片管理
            </a>

            <a href="/admin/questions" class="btn">
                題目管理
            </a>

            <a href="/admin/responses" class="btn">
                批改用戶答案
            </a>

            <a href="/admin/payments" class="btn">
                付款審核
            </a>

            <a href="/admin/payment-instructions"
               class="btn">
                付款指示及QR Code
            </a>
        </p>
    </article>

    <article>
        <h2>用戶管理</h2>

        <div class="table-wrap">
        <table>
            <tr>
                <th>ID</th>
                <th>用戶名稱</th>
                <th>狀態</th>
                <th>操作</th>
            </tr>

            {% for x in users %}

            <tr>
                <td>{{ x.id }}</td>
                <td>{{ x.name }}</td>
                <td>{{ x.status }}</td>

                <td>
                    {% for op,label in [
                        ('grant','開通'),
                        ('revoke','取消開通'),
                        ('resettrial','重設免費試用'),
                        ('resetrun','清除目前練習')
                    ] %}

                    <form method="post"
                        action="/admin/user/{{ x.id }}/{{ op }}"
                        class="inline"
                        onsubmit="return confirm('確定執行此操作？')">

                        {{ token() }}

                        <button>{{ label }}</button>
                    </form>

                    {% endfor %}
                </td>
            </tr>

            {% endfor %}
        </table>
        </div>
    </article>

    <article>
        <h2>最近訂單</h2>

        <div class="table-wrap">
        <table>
            <tr>
                <th>訂單</th>
                <th>UID</th>
                <th>金額</th>
                <th>狀態</th>
            </tr>

            {% for o in orders %}
            <tr>
                <td>{{ o.ref[:14] }}…</td>
                <td>{{ o.uid }}</td>
                <td>HK${{ '%.2f' % (o.amount/100) }}</td>
                <td>
                    {{ '已開通' if o.paid==1
                       else ('已取消' if o.paid==-1 else '待付款') }}
                </td>
            </tr>
            {% endfor %}
        </table>
        </div>
    </article>

    <a href="/">返回首頁</a>
    """,
        users=users,
        orders=orders,
        question_count=question_count,
        pending_count=pending_count
    )


@app.post("/admin/user/<int:uid>/<op>")
def admin_user_action(uid, op):
    require_admin()

    if not one(
        "SELECT 1 FROM users WHERE id=?",
        (uid,)
    ):
        abort(404)

    with db():
        db().execute("BEGIN IMMEDIATE")

        if op == "grant":
            if not paid(uid):
                db().execute(
                    """
                    INSERT INTO orders(ref,uid,amount,paid)
                    VALUES (?,?,?,1)
                    """,
                    (
                        "admin-" + secrets.token_hex(12),
                        uid,
                        PRICE
                    )
                )

        elif op == "revoke":
            db().execute(
                """
                UPDATE orders SET paid=-1
                WHERE uid=? AND paid=1
                """,
                (uid,)
            )

        elif op == "resettrial":
            db().execute(
                """
                UPDATE users
                SET trial_used=0
                WHERE id=?
                """,
                (uid,)
            )

        elif op == "resetrun":
            db().execute(
                "DELETE FROM runs WHERE uid=?",
                (uid,)
            )

        else:
            abort(400, "操作不正確。")

    flash("用戶資料已更新。")

    return redirect("/admin", 303)


# ============================================================
# ADMIN PAYMENT MANAGEMENT
# ============================================================

@app.get("/admin/payment-instructions")
def payment_instructions():
    require_admin()

    return page("""
    <article>
        <h1>付款指示管理</h1>

        <a href="/admin">← 管理介面</a>

        <form method="post"
              action="/admin/payment-instructions"
              enctype="multipart/form-data">

            {{ token() }}

            <label>
                轉數快付款指示
                <textarea name="instructions"
                    rows="8">{{ instructions }}</textarea>
            </label>

            {% if qr %}
                <img class="qr"
                    src="/payment-qr"
                    alt="QR Code">

                <label>
                    <input type="checkbox"
                        name="remove_qr" value="1">
                    移除目前QR Code
                </label>
            {% endif %}

            <label>
                上載新QR Code
                <input type="file"
                    name="qr"
                    accept="image/png,image/jpeg">
            </label>

            <button>儲存付款指示</button>
        </form>
    </article>
    """,
        instructions=setting("payment_instructions"),
        qr=setting("payment_qr")
    )


@app.post("/admin/payment-instructions")
def payment_instructions_save():
    require_admin()

    file = request.files.get("qr")

    new_name = None

    if file and file.filename:
        new_name, mime = save_upload(
            file,
            QR_DIR,
            {
                "image/png": "png",
                "image/jpeg": "jpg"
            }
        )

    with db():
        save_setting(
            "payment_instructions",
            request.form.get(
                "instructions", ""
            )[:8000]
        )

        if request.form.get("remove_qr"):
            save_setting("payment_qr", "")

        if new_name:
            save_setting("payment_qr", new_name)

    flash("付款指示已儲存。")

    return redirect(
        "/admin/payment-instructions",
        303
    )


@app.get("/admin/payments")
def admin_payments():
    require_admin()

    rows = all_rows(
        """
        SELECT p.*,u.name AS uname
        FROM payment_proofs p
        JOIN users u ON p.uid=u.id
        ORDER BY p.created DESC
        LIMIT 300
        """
    )

    return page("""
    <h1>付款證明審核</h1>

    <a href="/admin">← 管理介面</a>

    {% for p in rows %}
    <article>

        <h2>{{ p.uname }}</h2>

        <p>提交時間：{{ p.created|hktime }}</p>
        <p>應付金額：HK${{ '%.2f' % (p.amount/100) }}</p>
        <p>備註：{{ p.note }}</p>
        <p>狀態：{{ p.status }}</p>

        {% if p.mime in ['image/png','image/jpeg'] %}
            <img src="/pay/proof/{{ p.id }}"
                style="max-width:100%;max-height:500px">
        {% else %}
            <a href="/pay/proof/{{ p.id }}">
                下載付款證明
            </a>
        {% endif %}

        {% if p.status=='pending' %}
            <p>
                請核實實際收款後才批准。
            </p>

            {{ action(
                '/admin/payments/' ~ p.id ~ '/approve',
                '批准並開通'
            ) }}

            {{ action(
                '/admin/payments/' ~ p.id ~ '/reject',
                '拒絕'
            ) }}
        {% endif %}

        <form method="post"
            action="/admin/payments/{{ p.id }}/delete"
            onsubmit="return confirm('確定刪除付款證明？')">

            {{ token() }}

            <button class="danger">刪除證明</button>
        </form>
    </article>

    {% else %}
        <article>目前沒有付款證明。</article>
    {% endfor %}
    """, rows=rows)


@app.post("/admin/payments/<int:pid>/<op>")
def review_payment(pid, op):
    admin_user = require_admin()

    with db():
        db().execute("BEGIN IMMEDIATE")

        row = one(
            "SELECT * FROM payment_proofs WHERE id=?",
            (pid,)
        )

        if not row:
            abort(404)

        if op == "delete":
            db().execute(
                "DELETE FROM payment_proofs WHERE id=?",
                (pid,)
            )

        elif (
            op in ("approve", "reject")
            and row["status"] == "pending"
        ):
            status = (
                "approved"
                if op == "approve"
                else "rejected"
            )

            db().execute(
                """
                UPDATE payment_proofs
                SET status=?,reviewed_by=?,reviewed_at=?
                WHERE id=?
                """,
                (
                    status,
                    admin_user["id"],
                    time.time(),
                    pid
                )
            )

            if op == "approve" and not paid(row["uid"]):
                db().execute(
                    """
                    INSERT INTO orders(ref,uid,amount,paid)
                    VALUES (?,?,?,1)
                    """,
                    (
                        "proof-" + secrets.token_hex(12),
                        row["uid"],
                        PRICE
                    )
                )

        else:
            abort(400, "付款記錄已處理或操作不正確。")

    if op == "delete":
        path = (
            PROOF_DIR / str(row["uid"])
            / Path(row["filename"]).name
        )

        path.unlink(missing_ok=True)

    flash("付款記錄已更新。")

    return redirect("/admin/payments", 303)


# ============================================================
# ADMIN QUESTION MANAGEMENT
# ============================================================

@app.get("/admin/questions")
def admin_questions():
    require_admin()

    rows = all_rows(
        "SELECT * FROM questions ORDER BY section,id"
    )

    return page("""
    <h1>題目管理</h1>

    <a href="/admin">← 返回管理介面</a>

    <article>
        <p>題庫總數：{{ rows|length }} 題</p>

        <a class="btn" href="/admin/questions/new">
            ＋ 新增題目
        </a>
    </article>

    <article>
        <h2>AI 自動生成題目</h2>

        {% if ai_enabled %}

        <form method="post"
              action="/admin/questions/autogen">

            {{ token() }}

            <label>
                題目分類
                <select name="section">
                    {% for key,label in sections.items() %}
                        {% if key != 'news' %}
                            <option value="{{ key }}">
                                {{ label }}
                            </option>
                        {% endif %}
                    {% endfor %}
                </select>
            </label>

            <label>
                數量
                <input type="number" name="count"
                    min="1" max="5" value="3">
            </label>

            <button>生成題目草稿</button>

            <p>
                <small>
                    AI題目預設為停用，請核實內容後再啟用。
                    時事題請手動加入已核實日期及來源。
                </small>
            </p>
        </form>

        {% else %}
            <p>尚未設定 OPENAI_API_KEY。</p>
        {% endif %}
    </article>

    {% for key,label in sections.items() %}

    <article>
        <h2>{{ label }}</h2>

        <div class="table-wrap">
        <table>
            <tr>
                <th>ID</th>
                <th>題目</th>
                <th>狀態</th>
                <th>動作</th>
            </tr>

            {% for q in rows if q.section==key %}
            <tr>
                <td>{{ q.id }}</td>
                <td>{{ q.question }}</td>

                <td>
                    {{ '啟用' if q.enabled else '停用' }}
                </td>

                <td>
                    <a href="/admin/questions/{{ q.id }}/edit">
                        編輯
                    </a>

                    {{ action(
                        '/admin/questions/' ~ q.id ~ '/toggle',
                        '停用' if q.enabled else '啟用'
                    ) }}

                    <form method="post"
                        action="/admin/questions/{{ q.id }}/delete"
                        onsubmit="return confirm('確定刪除此題？')">

                        {{ token() }}
                        <button class="danger">刪除</button>
                    </form>
                </td>
            </tr>
            {% endfor %}
        </table>
        </div>
    </article>
    {% endfor %}
    """,
        rows=rows,
        sections=SECTIONS,
        ai_enabled=bool(OPENAI_API_KEY)
    )


@app.get("/admin/questions/new")
@app.get("/admin/questions/<int:qid>/edit")
def question_form(qid=None):
    require_admin()

    q = {
        "id": 0,
        "section": "intro",
        "question": "",
        "answer": "",
        "follow": "",
        "framework": "",
        "published": "",
        "source": "",
        "enabled": 1
    }

    if qid is not None:
        row = one(
            "SELECT * FROM questions WHERE id=?",
            (qid,)
        )

        if not row:
            abort(404)

        q = dict(row)

        q["follow"] = "\n".join(
            parse_follow(q["follow"])
        )

    return page("""
    <article>
        <h1>{{ '編輯題目' if q.id else '新增題目' }}</h1>

        <a href="/admin/questions">← 題目管理</a>

        <form method="post" action="/admin/questions/save">

            {{ token() }}

            <input type="hidden" name="id" value="{{ q.id }}">

            <label>
                分區
                <select name="section">
                    {% for key,label in sections.items() %}
                    <option value="{{ key }}"
                        {% if q.section==key %}selected{% endif %}>
                        {{ label }}
                    </option>
                    {% endfor %}
                </select>
            </label>

            <label>
                題目
                <textarea name="question"
                    rows="3" required>{{ q.question }}</textarea>
            </label>

            <label>
                參考答案
                <textarea name="answer"
                    rows="8" required>{{ q.answer }}</textarea>
            </label>

            <label>
                追問（每行一條）
                <textarea name="follow"
                    rows="5">{{ q.follow }}</textarea>
            </label>

            <label>
                思考框架
                <textarea name="framework"
                    rows="6">{{ q.framework }}</textarea>
            </label>

            <label>
                新聞日期
                <input type="date" name="published"
                    value="{{ q.published }}">
            </label>

            <label>
                來源
                <input type="url" name="source"
                    value="{{ q.source }}">
            </label>

            <label>
                <input type="checkbox" name="enabled"
                    value="1"
                    {% if q.enabled %}checked{% endif %}>
                啟用題目
            </label>

            <button>儲存題目</button>
        </form>
    </article>
    """, q=q, sections=SECTIONS)


@app.post("/admin/questions/save")
def question_save():
    require_admin()

    qid = request.form.get("id", 0, type=int)

    section = request.form.get("section", "")

    question = request.form.get(
        "question", ""
    ).strip()

    answer = request.form.get(
        "answer", ""
    ).strip()

    framework = request.form.get(
        "framework", ""
    ).strip()

    follow = parse_follow(
        request.form.get("follow", "")
    )

    published = request.form.get(
        "published", ""
    ).strip()

    source = request.form.get(
        "source", ""
    ).strip()

    enabled = int(bool(request.form.get("enabled")))

    if section not in SECTIONS:
        abort(400, "分類不正確。")

    if not question or not answer:
        abort(400, "題目及答案不能留空。")

    if source and not source.startswith("https://"):
        abort(400, "來源必須使用HTTPS。")

    if section == "news":
        try:
            pub_date = date.fromisoformat(published)
        except ValueError:
            abort(400, "請填寫有效新聞日期。")

        if pub_date > datetime.now(HK).date():
            abort(400, "新聞日期不能是未來日期。")

        if not source:
            abort(400, "時事題必須填寫來源。")

    values = (
        section,
        question,
        answer,
        encode(follow),
        framework,
        published,
        source,
        enabled
    )

    with db():
        if qid:
            db().execute(
                """
                UPDATE questions
                SET section=?,question=?,answer=?,
                    follow=?,framework=?,published=?,
                    source=?,enabled=?
                WHERE id=?
                """,
                values + (qid,)
            )

        else:
            db().execute(
                """
                INSERT INTO questions(
                    section,question,answer,follow,
                    framework,published,source,enabled
                )
                VALUES (?,?,?,?,?,?,?,?)
                """,
                values
            )

    flash("題目已成功儲存。")

    return redirect("/admin/questions", 303)


@app.post("/admin/questions/<int:qid>/<op>")
def question_action(qid, op):
    require_admin()

    with db():
        if op == "toggle":
            db().execute(
                """
                UPDATE questions
                SET enabled=1-enabled
                WHERE id=?
                """,
                (qid,)
            )

        elif op == "delete":
            db().execute(
                "DELETE FROM questions WHERE id=?",
                (qid,)
            )

        else:
            abort(400)

    return redirect("/admin/questions", 303)


# ============================================================
# AI QUESTION GENERATION
# ============================================================

@app.post("/admin/questions/autogen")
def generate_questions():
    require_admin()

    if not OPENAI_API_KEY:
        abort(400, "未設定AI功能。")

    section = request.form.get("section", "")

    count = request.form.get(
        "count", 3, type=int
    )

    if section not in SECTIONS or section == "news":
        abort(400, "請選擇有效分區。")

    count = max(1, min(5, count))

    existing = [
        row["question"]
        for row in all_rows(
            """
            SELECT question FROM questions
            WHERE section=? LIMIT 60
            """,
            (section,)
        )
    ]

    prompt = f"""
Generate {count} original interview practice questions
in Traditional Chinese using natural Hong Kong Cantonese.

Section: {SECTIONS[section]}.

Focus on communication, public service, judgement,
teamwork, personal experience and professional conduct.

Do not invent government statistics, current officials,
laws, current events or official announcements.

Return a JSON object with this structure:

{{
  "questions": [
    {{
      "question": "question",
      "answer": "model answer",
      "follow": ["follow up 1", "follow up 2"],
      "framework": "thinking framework"
    }}
  ]
}}

Do not repeat these questions:
{encode(existing)}
"""

    payload = {
        "model": OPENAI_MODEL,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "response_format": {
            "type": "json_object"
        }
    }

    api_request = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=encode(payload).encode("utf-8"),
        headers={
            "Authorization": "Bearer " + OPENAI_API_KEY,
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(
            api_request,
            timeout=25
        ) as result:
            response = json.loads(result.read())

        content = response["choices"][0]["message"]["content"]

        generated = json.loads(content)["questions"]

        if not isinstance(generated, list):
            raise ValueError("Invalid question list.")

        saved = 0

        with db():
            for item in generated[:count]:
                if not isinstance(item, dict):
                    continue

                question = str(
                    item.get("question") or ""
                ).strip()

                answer = str(
                    item.get("answer") or ""
                ).strip()

                if not question or not answer:
                    continue

                if one(
                    """
                    SELECT 1 FROM questions
                    WHERE section=? AND question=?
                    """,
                    (section, question)
                ):
                    continue

                db().execute(
                    """
                    INSERT INTO questions(
                        section,question,answer,follow,
                        framework,enabled
                    )
                    VALUES (?,?,?,?,?,0)
                    """,
                    (
                        section,
                        question,
                        answer,
                        encode(parse_follow(
                            item.get("follow")
                        )),
                        str(item.get("framework") or "")
                    )
                )

                saved += 1

        flash(
            f"已生成 {saved} 題草稿，請核實後啟用。"
        )

    except Exception:
        app.logger.exception(
            "AI question generation failed."
        )

        flash("AI生成失敗，請檢查模型設定及API服務。")

    return redirect("/admin/questions", 303)


# ============================================================
# ADMIN GRADING
# ============================================================

@app.get("/admin/responses")
def admin_responses():
    require_admin()

    rows = all_rows(
        """
        SELECT r.*,u.name AS uname
        FROM responses r
        JOIN users u ON u.id=r.uid
        ORDER BY r.updated DESC
        LIMIT 300
        """
    )

    results = []

    for row in rows:
        item = dict(row)

        if not item["question_text"]:
            run = one(
                """
                SELECT cards FROM runs
                WHERE uid=? AND start=?
                """,
                (row["uid"], row["run_start"])
            )

            if run:
                try:
                    cards = json.loads(run["cards"])

                    item["question_text"] = (
                        cards[row["card_idx"]]["question"]
                    )

                except (
                    ValueError,
                    IndexError,
                    TypeError,
                    KeyError
                ):
                    pass

        results.append(item)

    return page("""
    <h1>批改用戶答案</h1>

    <a href="/admin">← 返回管理介面</a>

    {% for r in rows %}
    <article>

        <small>
            {{ r.uname }} ·
            {{ r.updated|hktime }} ·
            第 {{ r.card_idx+1 }} 題
        </small>

        <h2>
            {{ r.question_text or '舊題目記錄未能取得' }}
        </h2>

        {% if r.text %}
            <p class="pre">{{ r.text }}</p>
        {% endif %}

        {% if r.audio_file %}
            <audio controls src="/audio/{{ r.id }}"></audio>
        {% endif %}

        <form method="post"
              action="/admin/responses/{{ r.id }}/score">

            {{ token() }}

            <label>
                評分（0至100）
                <input type="number" name="score"
                    min="0" max="100"
                    value="{{ r.score if r.score is not none else '' }}">
            </label>

            <label>
                評語
                <textarea name="comment"
                    rows="5">{{ r.comment }}</textarea>
            </label>

            <button>儲存評分</button>
        </form>

        {{ action(
            '/admin/responses/' ~ r.id ~ '/clear',
            '清除評分'
        ) }}

        <form method="post"
            action="/admin/responses/{{ r.id }}/delete"
            onsubmit="return confirm('確定刪除此答案？')">

            {{ token() }}

            <button class="danger">刪除答案</button>
        </form>
    </article>

    {% else %}
        <article>目前沒有用戶答案。</article>
    {% endfor %}
    """, rows=results)


@app.post("/admin/responses/<int:rid>/<op>")
def grade_response(rid, op):
    admin_user = require_admin()

    row = one(
        "SELECT * FROM responses WHERE id=?",
        (rid,)
    )

    if not row:
        abort(404)

    with db():
        if op == "score":
            raw = request.form.get(
                "score", ""
            ).strip()

            score = None

            if raw:
                try:
                    score = int(raw)
                except ValueError:
                    abort(400, "分數格式不正確。")

                if not 0 <= score <= 100:
                    abort(400, "分數必須為0至100。")

            comment = request.form.get(
                "comment", ""
            ).strip()[:4000]

            db().execute(
                """
                UPDATE responses
                SET score=?,comment=?,
                    scored_by=?,scored_at=?
                WHERE id=?
                """,
                (
                    score,
                    comment,
                    admin_user["id"],
                    time.time(),
                    rid
                )
            )

        elif op == "clear":
            db().execute(
                """
                UPDATE responses
                SET score=NULL,
                    comment='',
                    scored_by=NULL,
                    scored_at=NULL
                WHERE id=?
                """,
                (rid,)
            )

        elif op == "delete":
            db().execute(
                "DELETE FROM responses WHERE id=?",
                (rid,)
            )

        else:
            abort(400)

    if op == "delete" and row["audio_file"]:
        path = (
            AUDIO_DIR
            / str(row["uid"])
            / Path(row["audio_file"]).name
        )

        path.unlink(missing_ok=True)

    flash("答案記錄已更新。")

    return redirect("/admin/responses", 303)


# ============================================================
# ERROR PAGES
# ============================================================

@app.errorhandler(400)
@app.errorhandler(401)
@app.errorhandler(403)
@app.errorhandler(404)
@app.errorhandler(409)
@app.errorhandler(413)
@app.errorhandler(429)
@app.errorhandler(503)
def error_page(error):
    message = error.description

    if error.code == 413:
        message = (
            "檔案太大。示範影片上限100MB，"
            "其他上載檔案上限15MB。"
        )

    return page("""
    <article>
        <h1>未能完成操作</h1>

        <p>{{ message }}</p>

        <a class="btn" href="/">返回首頁</a>
    </article>
    """, message=message), error.code


@app.errorhandler(500)
def server_error(error):
    return page("""
    <article>
        <h1>系統暫時未能完成操作</h1>

        <p>
            請稍後再試。
            如問題持續，請聯絡管理員。
        </p>

        <a class="btn" href="/">返回首頁</a>
    </article>
    """), 500


@app.get("/health")
def health():
    one("SELECT 1")

    return {
        "status": "ok",
        "version": "3.0"
    }


# ============================================================
# START APPLICATION
# ============================================================

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )
