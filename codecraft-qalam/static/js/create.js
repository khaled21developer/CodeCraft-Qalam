// دالة كتابة المقال من العنوان
async function writeArticle() {
  // حقل العنوان
  const title = document.getElementById('articleTitle').value.trim();
  // التأكد من كتابة عنوان
  if (!title) { showToast('اكتب عنوان المقال أولاً.', 'error'); return; }
  // زر الكتابة
  const writeButton = document.querySelector('[onclick="writeArticle()"]');
  // زر الاستمرار
  const continueButton = document.getElementById('continue-button');
  // تعطيل زر الاستمرار أثناء الكتابة
  continueButton.disabled = true;
  // حالة التحميل
  setLoading(writeButton, true, 'جاري الكتابة...');
  // محاولة الكتابة
  try {
    // كتابة المقال في حقل maqal
    await chatgptCall('article', title, document.getElementById('maqal'));
    // تفعيل زر الاستمرار
    continueButton.disabled = false;
    // كتابة الكلمات المفتاحية ثم الصورة
    await writeKeywords(title);
  } catch (error) {
    // عرض الخطأ
    showToast(error.message, 'error');
  } finally {
    // إرجاع الزر
    setLoading(writeButton, false);
  }
}

// دالة إكمال المقال
async function extendArticle() {
  // زر الاستمرار
  const continueButton = document.getElementById('continue-button');
  // حقل المقال
  const article = document.getElementById('maqal');
  // التأكد من وجود مقال
  if (!article.value.trim()) { showToast('لا يوجد مقال لإكماله.', 'error'); return; }
  // حالة التحميل
  setLoading(continueButton, true, 'جاري الإكمال...');
  // محاولة الإكمال
  try {
    // إضافة فاصل قبل الإكمال
    article.value += '\n\n';
    // إرسال آخر جزء من المقال وإضافة الإكمال دون مسح النص
    await chatgptCall('extend', article.value.slice(-6000), article, false);
  } catch (error) {
    // عرض الخطأ
    showToast(error.message, 'error');
  } finally {
    // إرجاع الزر
    setLoading(continueButton, false);
  }
}

// دالة كتابة الكلمات المفتاحية ثم توليد الصورة
async function writeKeywords(title) {
  // كتابة الكلمات في حقل keywords
  await chatgptCall('keywords', title, document.getElementById('keywords'));
  // توليد الصورة
  generateImage();
}
