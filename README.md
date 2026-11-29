# Facebook Page Agent / وكيل صفحة فيسبوك

Python tool that helps run your Facebook Page through the **official Meta Graph API** (no browser automation, no personal-account login).

- Writes a weekly post on a topic you give it, you approve, it publishes or schedules.
- Reads new comments and Messenger messages, drafts Arabic replies. Default mode: you approve each reply. Optional `auto` mode.
- Skips rude / off-topic / needs-owner questions (the AI answers SKIP).

## الإعداد على ويندوز (خطوة خطوة)

### 1) بايثون
نزّل Python 3.11+ من python.org وأثناء التثبيت علّم على **Add Python to PATH**.
افتح PowerShell داخل فولدر المشروع:
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

### 2) تطبيق Meta (مرة واحدة)
1. ادخل developers.facebook.com بحسابك، اضغط My Apps ثم Create App، النوع Business (أو Other).
2. من Graph API Explorer اختار تطبيقك، ثم Get Page Access Token.
3. اطلب الصلاحيات: `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`, `pages_manage_engagement`, `pages_messaging`.
4. اختار صفحتك. لأنك أدمن على الصفحة ومالك التطبيق، التطبيق في وضع Development بيشتغل معاك من غير App Review.

### 3) التوكن
التوكن اللي بيطلع قصير العمر. حوله لطويل من Access Token Tool أو:
`GET /oauth/access_token?grant_type=fb_exchange_token&client_id=APP_ID&client_secret=APP_SECRET&fb_exchange_token=SHORT_TOKEN`
ثم اطلب `GET /me/accounts` بالتوكن الطويل، وخد `access_token` و `id` الخاصين بصفحتك. Page token المأخوذ من user token طويل ما بينتهيش عادة. حطهم في `.env`:
`FB_PAGE_ID` و `FB_PAGE_ACCESS_TOKEN`.
**التوكن زي الباسورد: ماتبعتوش لحد ولا ترفعه على GitHub.**

### 4) الذكاء الاصطناعي
حط `LLM_API_KEY` في `.env` (أي API متوافق مع OpenAI).

### 5) تجربة
```
python main.py check          # لازم يطبع اسم الصفحة
python main.py topic "أنواع الـ loops في بايثون"
python main.py post           # يكتب مسودة
python main.py publish        # ينشر (أو --days 2 للجدولة)
python main.py run            # يجيب الكومنتات والرسائل ويقترح ردود وتوافق عليها
```

### 6) تشغيل تلقائي
Task Scheduler في ويندوز: Create Basic Task، Daily كل ساعتين مثلا، Action: Start a program
- Program: `C:\path\to\project\.venv\Scripts\python.exe`
- Arguments: `main.py scan`
- Start in: فولدر المشروع
وبعدها وقت ما تفتح الكمبيوتر شغل `python main.py review` توافق على الردود.
لو عايز ردود تلقائي بالكامل غيّر `REPLY_MODE=auto` (على مسؤوليتك، راجع الردود أول أيام).

## حدود مهمة
- ماسنجر: الرد مسموح خلال 24 ساعة من آخر رسالة للشخص فقط.
- الرد على الكومنتات مسموح على بوستات الصفحة.
- أرقام الإصدار (`GRAPH_VERSION`) وأسماء الصلاحيات ممكن تتغير: راجع developers.facebook.com/docs/graph-api و pages-api.
