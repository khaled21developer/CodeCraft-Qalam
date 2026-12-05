// دالة تلخيص المقال ثم العنوان ثم الكلمات المفتاحية ثم الصورة
async function summarizeArticle() {
  // النص المراد تلخيصه
  const text = document.getElementById('toSummarize').value.trim();
  // التأكد من وجود نص
  if (!text) { showToast('الصق المقال أولاً.', 'error'); return; }
  // زر التلخيص
  const button = document.querySelector('[onclick="summarizeArticle()"]');
  // حالة التحميل
  setLoading(button, true, 'جاري التلخيص...');
  // محاولة التنفيذ
  try {
    // حقل الملخص
    const summary = document.getElementById('summarized');
    // كتابة الملخص
    await chatgptCall('summary', text, summary);
    // كتابة العنوان من الملخص
    await chatgptCall('title', summary.value.slice(0, 3000), document.getElementById('title'));
    // كتابة الكلمات المفتاحية من الملخص
    await chatgptCall('keywords', summary.value.slice(0, 3000), document.getElementById('keywords'));
    // توليد الصورة (كان اسمها خاطئاً في النسخة القديمة)
    generateImage();
  } catch (error) {
    // عرض الخطأ
    showToast(error.message, 'error');
  } finally {
    // إرجاع الزر
    setLoading(button, false);
  }
}
