# استيراد التطبيق من app.py
from app import app

# تشغيل محلي عند تنفيذ الملف مباشرة
if __name__ == "__main__":
    # تشغيل السيرفر
    app.run()
