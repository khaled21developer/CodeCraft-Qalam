# استيراد مكتبة الطلبات للاتصال بـ Stability AI
import requests

# متغير يحفظ عميل OpenAI بعد إنشائه أول مرة
_client = None
# متغير يحفظ قاعدة المتجهات للمساعد الذكي
_vectorstore = None
# متغير يحفظ نموذج LangChain للمساعد الذكي
_llm = None


# خطأ خاص نرفعه عندما تكون الإعدادات ناقصة (مثل عدم وجود مفتاح)
class AIConfigError(RuntimeError):
    # لا يحتاج أي كود إضافي
    pass


# دالة تُرجع عميل OpenAI وتنشئه عند أول استخدام فقط
def get_client(config):
    # استخدام المتغير العام
    global _client
    # إذا لم يوجد مفتاح نرفع خطأ واضح بدل خطأ غامض
    if not config["OPENAI_API_KEY"]:
        # رسالة الخطأ تظهر للمستخدم بالعربية
        raise AIConfigError("لم يتم ضبط مفتاح OpenAI على السيرفر.")
    # إنشاء العميل مرة واحدة فقط
    if _client is None:
        # الاستيراد هنا حتى يعمل الموقع حتى لو لم تُثبّت المكتبة بعد
        from openai import OpenAI
        # إنشاء العميل بالمفتاح
        _client = OpenAI(api_key=config["OPENAI_API_KEY"])
    # إرجاع العميل الجاهز
    return _client


# دالة تبث رد النموذج جزءاً بجزء (Streaming)
def chat_stream(config, system_prompt, user_input):
    # الحصول على عميل OpenAI
    client = get_client(config)
    # إرسال الطلب مع تفعيل البث
    response = client.chat.completions.create(
        # النموذج من الإعدادات
        model=config["OPENAI_MODEL"],
        # الرسائل: تعليمات النظام ثم نص المستخدم
        messages=[
            # رسالة النظام
            {"role": "system", "content": system_prompt},
            # رسالة المستخدم
            {"role": "user", "content": user_input},
        ],
        # تفعيل البث
        stream=True,
    )
    # المرور على كل جزء يصل من النموذج
    for item in response:
        # التأكد أن الجزء يحتوي نصاً
        if item.choices and item.choices[0].delta and item.choices[0].delta.content:
            # إرسال الجزء مباشرة للمتصفح
            yield item.choices[0].delta.content


# دالة ترجع رداً كاملاً بدون بث (للترجمة القصيرة)
def chat_once(config, system_prompt, user_input):
    # الحصول على عميل OpenAI
    client = get_client(config)
    # إرسال الطلب
    response = client.chat.completions.create(
        # النموذج من الإعدادات
        model=config["OPENAI_MODEL"],
        # الرسائل
        messages=[
            # رسالة النظام
            {"role": "system", "content": system_prompt},
            # رسالة المستخدم
            {"role": "user", "content": user_input},
        ],
    )
    # إرجاع نص الرد
    return response.choices[0].message.content


# دالة تترجم الكلمات المفتاحية إلى وصف صورة بالإنجليزية
def keywords_to_image_prompt(config, keywords):
    # تعليمات النظام لكتابة وصف صورة مناسب
    system = (
        "Translate the given keywords into a short English image prompt "
        "for a clean, professional blog cover illustration. No text in the image."
    )
    # إرجاع الوصف الناتج
    return chat_once(config, system, keywords)


# دالة توليد صورة وإرجاعها بصيغة base64
def generate_image(config, prompt):
    # إذا وُجد مفتاح Stability نستخدمه
    if config["STABILITY_API_KEY"]:
        # إرسال الطلب إلى Stability
        response = requests.post(
            # رابط التوليد مع المحرك المحدد
            f"https://api.stability.ai/v1/generation/{config['STABILITY_ENGINE']}/text-to-image",
            # الترويسات مع المفتاح
            headers={
                # نوع المحتوى
                "Content-Type": "application/json",
                # نوع الرد المطلوب
                "Accept": "application/json",
                # المفتاح
                "Authorization": f"Bearer {config['STABILITY_API_KEY']}",
            },
            # إعدادات الصورة
            json={
                # الوصف
                "text_prompts": [{"text": prompt}],
                # قوة الالتزام بالوصف
                "cfg_scale": 7,
                # الارتفاع
                "height": 1024,
                # العرض
                "width": 1024,
                # عدد الصور
                "samples": 1,
                # عدد خطوات التوليد
                "steps": 30,
            },
            # مهلة الانتظار بالثواني
            timeout=120,
        )
        # رفع خطأ إذا فشل الطلب
        response.raise_for_status()
        # إرجاع الصورة بصيغة base64
        return response.json()["artifacts"][0]["base64"]
    # وإلا نستخدم OpenAI لتوليد الصورة
    client = get_client(config)
    # إرسال طلب توليد الصورة
    result = client.images.generate(
        # نموذج الصور من الإعدادات
        model=config["OPENAI_IMAGE_MODEL"],
        # الوصف
        prompt=prompt,
        # المقاس
        size="1024x1024",
    )
    # إرجاع الصورة بصيغة base64
    return result.data[0].b64_json


# دالة تحويل ملف صوتي إلى نص
def transcribe(config, path):
    # الحصول على عميل OpenAI
    client = get_client(config)
    # فتح الملف بوضع القراءة الثنائية
    with open(path, "rb") as audio_file:
        # إرسال الملف لنموذج التفريغ
        transcript = client.audio.transcriptions.create(
            # النموذج من الإعدادات
            model=config["OPENAI_TRANSCRIBE_MODEL"],
            # الملف
            file=audio_file,
        )
    # إرجاع النص
    return transcript.text


# دالة تبني قاعدة المعرفة عند أول سؤال فقط
def _get_vectorstore(config):
    # استخدام المتغير العام
    global _vectorstore
    # بناء القاعدة مرة واحدة فقط
    if _vectorstore is None:
        # استيراد كلاس المستند
        from langchain_core.documents import Document
        # استيراد قاعدة المتجهات في الذاكرة
        from langchain_core.vectorstores import InMemoryVectorStore
        # استيراد Embeddings من OpenAI
        from langchain_openai import OpenAIEmbeddings
        # قراءة ملف المعرفة بترميز يدعم العربية
        with open(config["KNOWLEDGE_FILE"], encoding="utf-8") as f:
            # قراءة النص كاملاً
            text = f.read()
        # تقسيم النص عند كل سطر فارغ إلى مستندات
        documents = [Document(page_content=p.strip()) for p in text.split("\n\n") if p.strip()]
        # بناء القاعدة بالمفتاح من الإعدادات
        _vectorstore = InMemoryVectorStore.from_documents(
            # المستندات
            documents,
            # نموذج الـ Embeddings
            OpenAIEmbeddings(api_key=config["OPENAI_API_KEY"]),
        )
    # إرجاع القاعدة
    return _vectorstore


# دالة المساعد الذكي: تجيب من ملف المعرفة
def assistant_answer(config, question):
    # استخدام المتغير العام للنموذج
    global _llm
    # التأكد من وجود المفتاح
    if not config["OPENAI_API_KEY"]:
        # رسالة واضحة
        raise AIConfigError("لم يتم ضبط مفتاح OpenAI على السيرفر.")
    # إنشاء النموذج مرة واحدة
    if _llm is None:
        # استيراد نموذج المحادثة
        from langchain_openai import ChatOpenAI
        # إنشاء النموذج
        _llm = ChatOpenAI(model=config["OPENAI_MODEL"], api_key=config["OPENAI_API_KEY"])
    # البحث عن أقرب 3 مقاطع للسؤال
    docs = _get_vectorstore(config).similarity_search(question, k=3)
    # جمع المقاطع في نص واحد
    context = "\n".join(d.page_content for d in docs)
    # إرسال السؤال مع السياق
    response = _llm.invoke(
        # التعليمات للنموذج
        f"You are the support assistant of {config['SITE_NAME_EN']} ({config['SITE_NAME']}). "
        "Answer in Arabic, briefly and politely, using the context below. "
        "If the answer is not in the context, say you don't know and suggest contacting support.\n"
        f"Context:\n{context}\n\nUser question: {question}"
    )
    # إرجاع نص الإجابة
    return response.content
