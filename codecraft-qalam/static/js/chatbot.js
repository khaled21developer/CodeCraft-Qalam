// دالة تضيف رسالة إلى المحادثة وترجع عنصرها
function addMessage(text, cssClass) {
  // إنشاء عنصر الرسالة
  const div = document.createElement('div');
  // إضافة كلاس التنسيق
  div.classList.add(cssClass);
  // وضع النص بأمان (بدون HTML لمنع الثغرات)
  div.textContent = text;
  // إضافة الرسالة للقائمة
  document.getElementById('messageList').appendChild(div);
  // تمرير المحادثة للأسفل
  const body = document.getElementById('chatBody');
  // ضبط موضع التمرير
  body.scrollTop = body.scrollHeight;
  // إرجاع العنصر
  return div;
}

// دالة إرسال سؤال المستخدم للمساعد الذكي
async function langchainSend() {
  // حقل الإدخال
  const input = document.getElementById('humanInput');
  // زر الإرسال
  const button = document.getElementById('sendButton');
  // نص السؤال
  const question = input.value.trim();
  // تجاهل الرسالة الفارغة
  if (!question) return;
  // عرض سؤال المستخدم
  addMessage(question, 'humanMessage');
  // تفريغ حقل الإدخال
  input.value = '';
  // رسالة انتظار
  const reply = addMessage('يفكر...', 'botMessage');
  // تعطيل الزر
  button.disabled = true;
  // محاولة الإرسال
  try {
    // إرسال الطلب
    const response = await fetch('/langchain-gpt', {
      // نوع الطلب
      method: 'POST',
      // نوع المحتوى
      headers: { 'Content-Type': 'application/json' },
      // السؤال
      body: JSON.stringify({ user_input: question }),
    });
    // قراءة الرد
    const data = await response.json().catch(() => ({}));
    // عرض الإجابة أو رسالة الخطأ
    reply.textContent = response.ok ? data.answer : (data.error || 'تعذر الحصول على إجابة.');
  } catch (error) {
    // رسالة انقطاع الاتصال
    reply.textContent = 'تعذر الاتصال بالسيرفر.';
  } finally {
    // إعادة تفعيل الزر
    button.disabled = false;
    // تمرير المحادثة للأسفل
    document.getElementById('chatBody').scrollTop = 1e9;
  }
}

// الإرسال بزر Enter (و Shift+Enter لسطر جديد)
document.getElementById('humanInput').addEventListener('keydown', function (e) {
  // التحقق من الضغط على Enter بدون Shift
  if (e.key === 'Enter' && !e.shiftKey) {
    // منع السطر الجديد
    e.preventDefault();
    // إرسال الرسالة
    langchainSend();
  }
});
