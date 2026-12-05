// دالة تفريغ الملف الصوتي ثم كتابة الكلمات المفتاحية والصورة
async function transcribeFunction() {
  // زر التفريغ
  const button = document.getElementById('transcribeAudio');
  // حقل النص الناتج
  const textarea = document.getElementById('toSummarize');
  // حقل الملف
  const fileInput = document.getElementById('file');
  // التأكد من اختيار ملف
  if (!fileInput.files.length) { showToast('اختر ملفاً صوتياً أولاً.', 'error'); return; }
  // تجهيز بيانات النموذج
  const formData = new FormData();
  // إضافة الملف
  formData.append('file', fileInput.files[0]);
  // حالة التحميل
  setLoading(button, true, 'جاري التفريغ...');
  // محاولة التفريغ
  try {
    // إرسال الملف
    const response = await fetch('/transcribe-api', { method: 'POST', body: formData });
    // قراءة الرد
    const data = await response.json().catch(() => ({}));
    // التعامل مع الخطأ
    if (!response.ok) throw new Error(data.error || 'تعذر تفريغ الملف.');
    // عرض النص
    textarea.value = data.text;
    // كتابة الكلمات المفتاحية من النص
    await chatgptCall('keywords', data.text.slice(0, 3000), document.getElementById('keywords'));
    // توليد الصورة
    generateImage();
  } catch (error) {
    // عرض الخطأ
    showToast(error.message, 'error');
  } finally {
    // إرجاع الزر
    setLoading(button, false);
  }
}
