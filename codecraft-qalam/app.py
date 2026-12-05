# استيراد مكتبة os للتعامل مع الملفات
import os
# استيراد tempfile لحفظ الملف الصوتي مؤقتاً
import tempfile
# استيراد time لحساب حدود الطلبات
import time
# استيراد مكتبة السجلات لطباعة الأخطاء على السيرفر
import logging
# استيراد deque و defaultdict لتخزين أوقات الطلبات
from collections import defaultdict, deque
# استيراد دالة تغليف الدوال
from functools import wraps

# استيراد أدوات Flask
from flask import Flask, Response, jsonify, render_template, request, stream_with_context

# استيراد الإعدادات
from config import Config
# استيراد خدمات الذكاء الاصطناعي
import ai_services as ai

# إنشاء التطبيق
app = Flask(__name__)
# تحميل الإعدادات من الكلاس
app.config.from_object(Config)
# تفعيل السجلات بمستوى المعلومات
logging.basicConfig(level=logging.INFO)
# إنشاء كائن السجل
log = logging.getLogger("qalam")

# تعليمات النظام لكل مهمة (على السيرفر حتى لا يستغل أحد مفتاحك لأغراض أخرى)
TASKS = {
    # كتابة مقال من عنوان
    "article": "The user will input a title. Write a well-structured, original article in Arabic "
               "with an introduction, clear subheadings and a conclusion. Use plain text, no markdown symbols.",
    # إكمال مقال
    "extend": "The user will input an article. Continue the article in Arabic in the same style. "
              "Only give the continuation, no repetition.",
    # كلمات مفتاحية
    "keywords": "Write 8 to 12 SEO keywords/tags in Arabic based on the input, separated by commas. Output keywords only.",
    # تلخيص
    "summary": "The user will input a text. Write a clear, short summary of it in Arabic.",
    # عنوان
    "title": "Give the following text one suitable, catchy title in Arabic. Output the title only.",
}

# قاموس يحفظ أوقات طلبات كل زائر
_hits = defaultdict(deque)


# دالة تحدد عنوان IP الحقيقي للزائر (خلف Nginx)
def client_ip():
    # قراءة الترويسة التي يضيفها Nginx
    forwarded = request.headers.get("X-Forwarded-For", "")
    # إرجاع أول عنوان أو عنوان الاتصال المباشر
    return forwarded.split(",")[0].strip() or request.remote_addr or "unknown"


# مزخرف يحدد عدد الطلبات لكل زائر في الدقيقة
def rate_limited(func):
    # الحفاظ على اسم الدالة الأصلية
    @wraps(func)
    # الدالة المغلِّفة
    def wrapper(*args, **kwargs):
        # الحد المسموح من الإعدادات
        limit = app.config["RATE_LIMIT_PER_MINUTE"]
        # الوقت الحالي
        now = time.time()
        # قائمة أوقات طلبات هذا الزائر
        hits = _hits[client_ip()]
        # حذف الطلبات الأقدم من دقيقة
        while hits and now - hits[0] > 60:
            # إزالة أقدم طلب
            hits.popleft()
        # إذا تجاوز الحد نرفض الطلب
        if limit and len(hits) >= limit:
            # رسالة للمستخدم مع كود 429
            return jsonify(error="عدد الطلبات كبير، انتظر دقيقة ثم حاول مجدداً."), 429
        # تسجيل وقت هذا الطلب
        hits.append(now)
        # تنفيذ الدالة الأصلية
        return func(*args, **kwargs)
    # إرجاع الدالة المغلِّفة
    return wrapper


# دالة تقرأ نص المستخدم وتتحقق منه
def read_text(data, key="user_input"):
    # قراءة النص وإزالة المسافات الزائدة
    text = (data.get(key) or "").strip()
    # إرجاع النص بعد قصّه للحد الأقصى
    return text[: app.config["MAX_INPUT_CHARS"]]


# إتاحة إعدادات الموقع لكل القوالب (الاسم، التواصل...)
@app.context_processor
def inject_site():
    # إرجاع الإعدادات كمتغير site
    return {"site": app.config}


# الصفحة الرئيسية
@app.route("/")
def index():
    # عرض القالب
    return render_template("index.html")


# صفحة كاتب المقالات
@app.route("/create-article")
def create_article():
    # عرض القالب
    return render_template("create-article.html")


# صفحة تلخيص المقالات
@app.route("/summarize-article")
def summarize_article():
    # عرض القالب
    return render_template("summarize-article.html")


# صفحة تفريغ الصوت
@app.route("/transcribe")
def transcribe():
    # عرض القالب
    return render_template("transcribe.html")


# صفحة المساعد الذكي (تُعرض داخل iframe)
@app.route("/chatbot")
def chatbot():
    # عرض القالب
    return render_template("chatbot.html")


# صفحة الخصوصية وشروط الاستخدام
@app.route("/privacy")
def privacy():
    # عرض القالب
    return render_template("privacy.html")


# مسار فحص صحة السيرفر (للمراقبة و Docker)
@app.route("/health")
def health():
    # إرجاع حالة السيرفر وهل المفتاح مضبوط
    return jsonify(status="ok", openai_configured=bool(app.config["OPENAI_API_KEY"]))


# واجهة الكتابة والتلخيص مع البث
@app.route("/gpt-api", methods=["POST"])
@rate_limited
def gpt_api():
    # قراءة JSON المرسل
    data = request.get_json(silent=True) or {}
    # اسم المهمة المطلوبة
    task = data.get("task")
    # قراءة نص المستخدم
    user_input = read_text(data)
    # رفض المهمة غير المعروفة
    if task not in TASKS:
        # رسالة خطأ
        return jsonify(error="مهمة غير معروفة."), 400
    # رفض النص الفارغ
    if not user_input:
        # رسالة خطأ
        return jsonify(error="الرجاء كتابة نص أولاً."), 400

    # دالة داخلية تبث الرد وتلتقط الأخطاء
    def generate():
        # محاولة البث
        try:
            # إرسال كل جزء يصل
            yield from ai.chat_stream(app.config, TASKS[task], user_input)
        # خطأ الإعدادات (مثل عدم وجود مفتاح)
        except ai.AIConfigError as e:
            # إرسال الرسالة للمستخدم
            yield f"\n⚠️ {e}"
        # أي خطأ آخر
        except Exception:
            # تسجيل الخطأ الحقيقي على السيرفر
            log.exception("gpt-api failed")
            # رسالة عامة للمستخدم
            yield "\n⚠️ تعذر إكمال الطلب الآن، حاول لاحقاً."

    # إرجاع الرد كبث نصي مع منع التخزين المؤقت في Nginx
    return Response(
        # البث مع سياق الطلب
        stream_with_context(generate()),
        # نوع المحتوى
        mimetype="text/plain; charset=utf-8",
        # إيقاف التخزين المؤقت ليظهر النص فوراً
        headers={"X-Accel-Buffering": "no", "Cache-Control": "no-cache"},
    )


# واجهة توليد الصور
@app.route("/sd-api", methods=["POST"])
@rate_limited
def sd_api():
    # قراءة JSON المرسل
    data = request.get_json(silent=True) or {}
    # قراءة الكلمات المفتاحية
    prompt = read_text(data, "prompt")[:1000]
    # رفض الطلب الفارغ
    if not prompt:
        # رسالة خطأ
        return jsonify(error="لا توجد كلمات مفتاحية لصناعة الصورة."), 400
    # محاولة التوليد
    try:
        # تحويل الكلمات إلى وصف إنجليزي
        english_prompt = ai.keywords_to_image_prompt(app.config, prompt)
        # توليد الصورة
        image_b64 = ai.generate_image(app.config, english_prompt)
        # إرجاع الصورة كرابط data صحيح (الفاصلة ضرورية)
        return jsonify(imageUrl="data:image/png;base64," + image_b64)
    # خطأ الإعدادات
    except ai.AIConfigError as e:
        # رسالة للمستخدم
        return jsonify(error=str(e)), 503
    # أي خطأ آخر
    except Exception:
        # تسجيل الخطأ
        log.exception("sd-api failed")
        # رسالة عامة
        return jsonify(error="تعذر إنشاء الصورة الآن، حاول لاحقاً."), 502


# الامتدادات الصوتية المسموحة
ALLOWED_AUDIO = {".mp3", ".mp4", ".mpeg", ".mpga", ".m4a", ".wav", ".webm", ".ogg"}


# واجهة تفريغ الصوت
@app.route("/transcribe-api", methods=["POST"])
@rate_limited
def transcribe_api():
    # قراءة الملف المرفوع
    uploaded = request.files.get("file")
    # التأكد من وجود ملف
    if not uploaded or not uploaded.filename:
        # رسالة خطأ
        return jsonify(error="اختر ملفاً صوتياً أولاً."), 400
    # استخراج الامتداد بأحرف صغيرة
    ext = os.path.splitext(uploaded.filename)[1].lower()
    # رفض الامتدادات غير المدعومة
    if ext not in ALLOWED_AUDIO:
        # رسالة خطأ
        return jsonify(error="صيغة الملف غير مدعومة."), 400
    # إنشاء ملف مؤقت بنفس الامتداد
    fd, temp_path = tempfile.mkstemp(suffix=ext)
    # إغلاق الواصف حتى نتمكن من الحفظ (مهم على ويندوز)
    os.close(fd)
    # محاولة التفريغ
    try:
        # حفظ الملف المرفوع
        uploaded.save(temp_path)
        # تحويل الصوت إلى نص
        text = ai.transcribe(app.config, temp_path)
        # إرجاع النص
        return jsonify(text=text)
    # خطأ الإعدادات
    except ai.AIConfigError as e:
        # رسالة للمستخدم
        return jsonify(error=str(e)), 503
    # أي خطأ آخر
    except Exception:
        # تسجيل الخطأ
        log.exception("transcribe failed")
        # رسالة عامة
        return jsonify(error="تعذر تفريغ الملف، تأكد من صيغته وحاول مجدداً."), 502
    # حذف الملف المؤقت في كل الأحوال
    finally:
        # التأكد أن الملف موجود قبل الحذف
        if os.path.exists(temp_path):
            # حذف الملف
            os.remove(temp_path)


# واجهة المساعد الذكي
@app.route("/langchain-gpt", methods=["POST"])
@rate_limited
def langchain_gpt():
    # قراءة JSON المرسل
    data = request.get_json(silent=True) or {}
    # قراءة السؤال بحد 1000 حرف
    question = read_text(data)[:1000]
    # رفض السؤال الفارغ
    if not question:
        # رسالة خطأ
        return jsonify(error="اكتب سؤالك أولاً."), 400
    # محاولة الإجابة
    try:
        # إرجاع الإجابة
        return jsonify(answer=ai.assistant_answer(app.config, question))
    # خطأ الإعدادات
    except ai.AIConfigError as e:
        # رسالة للمستخدم
        return jsonify(error=str(e)), 503
    # أي خطأ آخر
    except Exception:
        # تسجيل الخطأ
        log.exception("assistant failed")
        # رسالة عامة
        return jsonify(error="تعذر الحصول على إجابة الآن، حاول لاحقاً."), 502


# صفحة الخطأ 404
@app.errorhandler(404)
def not_found(_):
    # عرض صفحة الخطأ
    return render_template("error.html", code=404, message="الصفحة التي تبحث عنها غير موجودة."), 404


# خطأ حجم الملف الكبير
@app.errorhandler(413)
def too_large(_):
    # رسالة بالحجم المسموح
    return jsonify(error=f"حجم الملف أكبر من {app.config['MAX_UPLOAD_MB']} ميغابايت."), 413


# صفحة الخطأ 500
@app.errorhandler(500)
def server_error(_):
    # عرض صفحة الخطأ
    return render_template("error.html", code=500, message="حدث خطأ غير متوقع، نعمل على إصلاحه."), 500


# التشغيل المحلي فقط (على السيرفر نستخدم gunicorn)
if __name__ == "__main__":
    # تشغيل وضع التطوير
    app.run(debug=True)
