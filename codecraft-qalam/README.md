# قلم CodeCraft — CodeCraft Qalam

منصة عربية لصناعة المحتوى بالذكاء الاصطناعي، من تطوير **CodeCraft**.

| الأداة | ماذا تفعل |
|---|---|
| ✍️ كاتب المقالات | يكتب مقالاً كاملاً من العنوان، ويكمله عند الطلب، ثم يقترح كلمات مفتاحية وصورة |
| 📄 ملخص المقالات | يلخص النص ويقترح عنواناً وكلمات مفتاحية وصورة |
| 🎙️ تفريغ الصوت | يحول الملف الصوتي إلى نص قابل للنسخ والتنزيل |
| 🖼️ صناعة الصور | صورة غلاف للمقال (Stability AI أو OpenAI) |
| 🤖 المساعد الذكي | يجيب عن أسئلة الزوار من ملف المعرفة `questions.txt` (RAG) |

التقنيات: Python 3.10+، Flask 3، OpenAI API، LangChain، Bootstrap 5 RTL، Gunicorn، Nginx، Docker.

---

## 1) التشغيل على جهازك (ويندوز)

```bash
# إنشاء البيئة الافتراضية
python -m venv venv
# تفعيلها
venv\Scripts\activate
# تثبيت المكتبات
pip install -r requirements.txt
# نسخ ملف الإعدادات ثم ضع مفتاح OpenAI داخله
copy .env.example .env
# التشغيل
flask --app app run --debug
```

افتح: http://127.0.0.1:5000

على لينكس/ماك استخدم `source venv/bin/activate` و `cp .env.example .env`.

---

## 2) الرفع على سيرفر VPS (Ubuntu) — الطريقة الموصى بها

```bash
# تثبيت المتطلبات
sudo apt update && sudo apt install -y python3-venv nginx
# نسخ المشروع إلى مجلد الموقع
sudo mkdir -p /var/www/codecraft-qalam && sudo cp -r . /var/www/codecraft-qalam
cd /var/www/codecraft-qalam
# البيئة والمكتبات
sudo python3 -m venv venv && sudo venv/bin/pip install -r requirements.txt
# الإعدادات: ضع المفاتيح واسم الدومين
sudo cp .env.example .env && sudo nano .env
# الصلاحيات
sudo chown -R www-data:www-data /var/www/codecraft-qalam
# خدمة التشغيل الدائم
sudo cp deploy/qalam.service /etc/systemd/system/
sudo systemctl daemon-reload && sudo systemctl enable --now qalam
# إعداد Nginx (عدّل your-domain.com داخل الملف أولاً)
sudo cp deploy/nginx.conf /etc/nginx/sites-available/qalam
sudo ln -s /etc/nginx/sites-available/qalam /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
# شهادة HTTPS مجانية
sudo apt install -y certbot python3-certbot-nginx && sudo certbot --nginx -d your-domain.com
```

التحقق: افتح `https://your-domain.com/health` ويجب أن يظهر `"status": "ok"`.

### بديل: Docker

```bash
cp .env.example .env   # ثم عدّل المفاتيح
docker compose up -d --build
```

ثم استخدم نفس ملف Nginx (يمرر إلى المنفذ 8000).

---

## 3) الإعدادات (`.env`)

| المتغير | الوصف |
|---|---|
| `OPENAI_API_KEY` | **مطلوب** لكل الأدوات |
| `STABILITY_API_KEY` | اختياري للصور؛ إذا تُرك فارغاً تُستخدم OpenAI |
| `OPENAI_MODEL` | نموذج الكتابة (الافتراضي `gpt-4o-mini`) |
| `SITE_NAME`, `CONTACT_PHONE`, `CONTACT_EMAIL` | اسم الموقع وبيانات التواصل الظاهرة |
| `RATE_LIMIT_PER_MINUTE` | حد الطلبات لكل زائر في الدقيقة لحماية الرصيد |
| `MAX_UPLOAD_MB` | حجم الملف الصوتي الأقصى |

لتغيير إجابات المساعد الذكي عدّل `questions.txt` (كل سؤال وجوابه مفصولان بسطر فارغ) ثم أعد تشغيل الخدمة.

---

## 4) هيكل المشروع

```
app.py            المسارات والتحقق من المدخلات وحد الطلبات
ai_services.py    الاتصال بـ OpenAI و Stability و LangChain
config.py         قراءة الإعدادات من .env
wsgi.py           نقطة التشغيل لـ gunicorn
templates/        صفحات الموقع
static/           CSS و JS والصور والشعار
deploy/           ملفات Nginx و systemd
```

## 5) الأمان

- ملف `.env` لا يُرفع إلى GitHub ولا يُسلَّم للمشتري (موجود في `.gitignore`).
- تعليمات النماذج محفوظة على السيرفر، فلا يستطيع أحد استخدام مفتاحك لأغراض أخرى.
- حد لعدد الطلبات، وحد لطول النص، وفحص لصيغة وحجم الملف الصوتي.

---

© CodeCraft — للتواصل: 0597085030
