// دالة فتح وإغلاق نافذة المساعد الذكي
function toggleView() {
  // جلب الإطار
  const frame = document.getElementById('chatbotFrame');
  // تحميل صفحة المساعد عند أول فتح فقط (يسرّع تحميل الموقع)
  if (!frame.src && frame.dataset.src) frame.src = frame.dataset.src;
  // التبديل بين الإظهار والإخفاء
  frame.style.display = frame.style.display === 'none' ? 'block' : 'none';
}
