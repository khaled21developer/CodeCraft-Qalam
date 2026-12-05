# صورة بايثون خفيفة
FROM python:3.12-slim
# منع ملفات pyc وإظهار السجلات فوراً
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
# مجلد العمل
WORKDIR /app
# تثبيت المكتبات أولاً للاستفادة من الكاش
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# نسخ المشروع
COPY . .
# مستخدم غير root للأمان
RUN useradd -m appuser && chown -R appuser /app
USER appuser
# المنفذ
EXPOSE 8000
# التشغيل عبر gunicorn على كل الواجهات داخل الحاوية
CMD ["gunicorn", "-c", "gunicorn.conf.py", "--bind", "0.0.0.0:8000", "wsgi:app"]
