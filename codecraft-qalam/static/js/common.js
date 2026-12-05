// دالة تعرض إشعاراً صغيراً أعلى الصفحة (نجاح أو خطأ)
function showToast(message, type = 'success') {
  // جلب عنصر الإشعار
  const toastEl = document.getElementById('appToast');
  // إذا لم يوجد العنصر (مثل صفحة الشات) نستخدم alert
  if (!toastEl) { alert(message); return; }
  // وضع لون الإشعار حسب النوع
  toastEl.className = 'toast align-items-center border-0 text-bg-' + (type === 'error' ? 'danger' : 'success');
  // وضع نص الرسالة
  document.getElementById('appToastBody').textContent = message;
  // عرض الإشعار
  bootstrap.Toast.getOrCreateInstance(toastEl, { delay: 3500 }).show();
}

// دالة تضع الزر في حالة تحميل أو ترجعه لحالته الطبيعية
function setLoading(button, loading, text = 'جاري العمل...') {
  // إذا لم يوجد الزر نخرج
  if (!button) return;
  // حالة التحميل
  if (loading) {
    // حفظ محتوى الزر الأصلي مرة واحدة
    if (!button.dataset.label) button.dataset.label = button.innerHTML;
    // تعطيل الزر
    button.disabled = true;
    // عرض دائرة التحميل مع النص
    button.innerHTML = '<span class="spinner-border" role="status"></span> ' + text;
  } else {
    // إعادة تفعيل الزر
    button.disabled = false;
    // إرجاع محتواه الأصلي
    if (button.dataset.label) button.innerHTML = button.dataset.label;
  }
}

// دالة تضيف نصاً إلى عنصر (textarea تستخدم value، وغيرها textContent)
function appendText(element, text) {
  // التحقق من نوع العنصر
  if ('value' in element && element.tagName !== 'DIV') {
    // إضافة النص للقيمة
    element.value += text;
    // تمرير العنصر للأسفل ليتابع المستخدم الكتابة
    element.scrollTop = element.scrollHeight;
  } else {
    // إضافة النص بأمان بدون HTML
    element.textContent += text;
  }
}

// دالة ترسل المهمة للسيرفر وتعرض الرد أثناء وصوله (بث مباشر)
async function chatgptCall(task, userInput, outputElement, clearFirst = true) {
  // تفريغ مكان الناتج قبل البدء إذا طُلب ذلك
  if (clearFirst) {
    // تفريغ القيمة أو النص
    if ('value' in outputElement) outputElement.value = ''; else outputElement.textContent = '';
  }
  // إرسال الطلب
  const response = await fetch('/gpt-api', {
    // نوع الطلب
    method: 'POST',
    // نوع المحتوى
    headers: { 'Content-Type': 'application/json' },
    // البيانات: اسم المهمة ونص المستخدم
    body: JSON.stringify({ task: task, user_input: userInput }),
  });
  // إذا رفض السيرفر الطلب نعرض رسالته
  if (!response.ok) {
    // قراءة رسالة الخطأ
    const data = await response.json().catch(() => ({}));
    // رفع الخطأ ليتعامل معه من استدعى الدالة
    throw new Error(data.error || 'حدث خطأ، حاول مجدداً.');
  }
  // قارئ البث
  const reader = response.body.getReader();
  // محوّل البايتات إلى نص يدعم العربية
  const decoder = new TextDecoder('utf-8');
  // قراءة الأجزاء حتى النهاية
  while (true) {
    // قراءة جزء
    const { done, value } = await reader.read();
    // التوقف عند انتهاء البث
    if (done) break;
    // إضافة الجزء للعنصر
    appendText(outputElement, decoder.decode(value, { stream: true }));
  }
}

// دالة نسخ محتوى حقل إلى الحافظة
function clipboard(inputField) {
  // جلب الحقل
  const field = document.getElementById(inputField);
  // التأكد أن فيه نصاً
  if (!field || !field.value.trim()) { showToast('لا يوجد نص لنسخه.', 'error'); return; }
  // النسخ
  navigator.clipboard.writeText(field.value)
    // رسالة نجاح
    .then(() => showToast('تم النسخ ✓'))
    // رسالة فشل
    .catch(() => showToast('تعذر النسخ، انسخ يدوياً.', 'error'));
}

// دالة تنزيل محتوى حقل كملف نصي
function downloadText(inputField, filename) {
  // قراءة النص
  const text = document.getElementById(inputField).value;
  // التأكد من وجود نص
  if (!text.trim()) { showToast('لا يوجد نص لتنزيله.', 'error'); return; }
  // إنشاء ملف في الذاكرة
  const blob = new Blob([text], { type: 'text/plain;charset=utf-8' });
  // إنشاء رابط تنزيل
  const link = document.createElement('a');
  // ربط الملف بالرابط
  link.href = URL.createObjectURL(blob);
  // اسم الملف
  link.download = filename;
  // الضغط على الرابط
  link.click();
  // تحرير الذاكرة
  URL.revokeObjectURL(link.href);
}

// دالة توليد صورة من الكلمات المفتاحية
async function generateImage() {
  // حقل الكلمات المفتاحية
  const promptInput = document.getElementById('keywords');
  // زر الرسم
  const drawButton = document.getElementById('drawButton');
  // عنصر الصورة
  const outputImage = document.getElementById('outputImage');
  // زر التنزيل
  const downloadButton = document.getElementById('downloadButton');
  // التأكد من وجود كلمات
  if (!promptInput.value.trim()) { showToast('اكتب كلمات مفتاحية أولاً.', 'error'); return; }
  // حالة التحميل
  setLoading(drawButton, true, 'جاري الرسم...');
  // محاولة الطلب
  try {
    // إرسال الطلب
    const response = await fetch('/sd-api', {
      // نوع الطلب
      method: 'POST',
      // نوع المحتوى
      headers: { 'Content-Type': 'application/json' },
      // الكلمات المفتاحية
      body: JSON.stringify({ prompt: promptInput.value }),
    });
    // قراءة الرد
    const data = await response.json();
    // التعامل مع الخطأ
    if (!response.ok) throw new Error(data.error);
    // عرض الصورة
    outputImage.src = data.imageUrl;
    // تفعيل زر التنزيل
    if (downloadButton) downloadButton.disabled = false;
  } catch (error) {
    // عرض رسالة الخطأ
    showToast(error.message || 'تعذر إنشاء الصورة.', 'error');
  } finally {
    // إرجاع الزر
    setLoading(drawButton, false);
  }
}

// دالة تنزيل الصورة الناتجة
function downloadImage() {
  // عنصر الصورة
  const outputImage = document.getElementById('outputImage');
  // التأكد من وجود صورة
  if (!outputImage.src) return;
  // إنشاء رابط
  const link = document.createElement('a');
  // مصدر الصورة
  link.href = outputImage.src;
  // اسم الملف (الصورة PNG)
  link.download = 'codecraft-qalam-image.png';
  // الضغط على الرابط
  link.click();
}
