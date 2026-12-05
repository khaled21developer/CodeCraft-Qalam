# استيراد مكتبة os لقراءة متغيرات البيئة والمسارات
import os
# استيراد دالة تحميل ملف .env
from dotenv import load_dotenv

# تحديد مجلد المشروع بشكل مطلق حتى يعمل التطبيق مهما كان مجلد التشغيل
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
# تحميل المتغيرات من ملف .env الموجود داخل مجلد المشروع
load_dotenv(os.path.join(BASE_DIR, ".env"))


# دالة مساعدة تقرأ متغير بيئة كرقم صحيح مع قيمة افتراضية
def _int(name, default):
    # محاولة تحويل القيمة إلى رقم
    try:
        # إرجاع القيمة كرقم صحيح
        return int(os.getenv(name, default))
    # إذا كانت القيمة غير صالحة نرجع القيمة الافتراضية
    except (TypeError, ValueError):
        # إرجاع القيمة الافتراضية
        return default


# كلاس الإعدادات الذي يقرأه Flask
class Config:
    # المفتاح السري لـ Flask (يجب تغييره على السيرفر)
    SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-production")

    # اسم المنتج الظاهر في الموقع
    SITE_NAME = os.getenv("SITE_NAME", "قلم CodeCraft")
    # الاسم الإنجليزي للمنتج
    SITE_NAME_EN = os.getenv("SITE_NAME_EN", "CodeCraft Qalam")
    # رابط الموقع بعد الرفع (يُستخدم في وسوم SEO)
    SITE_URL = os.getenv("SITE_URL", "")
    # رقم الهاتف / واتساب الظاهر في قسم التواصل
    CONTACT_PHONE = os.getenv("CONTACT_PHONE", "0597085030")
    # البريد الإلكتروني الظاهر في قسم التواصل
    CONTACT_EMAIL = os.getenv("CONTACT_EMAIL", "info@codecraft.ps")

    # مفتاح OpenAI
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    # نموذج المحادثة والكتابة
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    # نموذج تحويل الصوت إلى نص
    OPENAI_TRANSCRIBE_MODEL = os.getenv("OPENAI_TRANSCRIBE_MODEL", "whisper-1")
    # نموذج الصور في OpenAI (يُستخدم إذا لم يوجد مفتاح Stability)
    OPENAI_IMAGE_MODEL = os.getenv("OPENAI_IMAGE_MODEL", "gpt-image-1")
    # مفتاح Stability AI لتوليد الصور (اختياري)
    STABILITY_API_KEY = os.getenv("STABILITY_API_KEY") or os.getenv("DREAMSTUDIO_KEY", "")
    # محرك Stability المستخدم
    STABILITY_ENGINE = os.getenv("STABILITY_ENGINE", "stable-diffusion-xl-1024-v1-0")

    # أقصى حجم لملف الصوت المرفوع بالميغابايت (حد Whisper هو 25)
    MAX_UPLOAD_MB = _int("MAX_UPLOAD_MB", 25)
    # تطبيق الحد على Flask بالبايت
    MAX_CONTENT_LENGTH = MAX_UPLOAD_MB * 1024 * 1024
    # أقصى عدد أحرف للنص المرسل للنموذج
    MAX_INPUT_CHARS = _int("MAX_INPUT_CHARS", 12000)
    # عدد الطلبات المسموح بها لكل زائر في الدقيقة (لحماية رصيدك)
    RATE_LIMIT_PER_MINUTE = _int("RATE_LIMIT_PER_MINUTE", 20)

    # مسار ملف معرفة المساعد الذكي
    KNOWLEDGE_FILE = os.path.join(BASE_DIR, "questions.txt")
