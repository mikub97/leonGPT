async function loadHistory() {
  const res = await fetch('/api/history');
  if (!res.ok) return;
  const msgs = await res.json();
  const container = document.getElementById('messages');
  container.innerHTML = '';
  msgs.forEach(m => appendMessage(m.role, m.content));
  container.scrollTop = container.scrollHeight;
}

function appendMessage(role, text) {
  const container = document.getElementById('messages');
  const div = document.createElement('div');
  div.className = role === 'user' ? 'text-end mb-2' : 'text-start mb-2';
  div.innerHTML = `<div class="badge ${role === 'user' ? 'bg-primary' : 'bg-secondary'}" style="font-size:100%;">${role}</div> <div>${escapeHtml(text).replace(/\n/g,'<br>')}</div>`;
  container.appendChild(div);
}

function escapeHtml(text) {
  var map = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;' };
  return String(text).replace(/[&<>"']/g, function(m) { return map[m]; });
}

document.addEventListener('DOMContentLoaded', () => {
  loadHistory();
  const sendBtn = document.getElementById('sendBtn');
  const promptEl = document.getElementById('prompt');
  sendBtn.addEventListener('click', sendPrompt);
  promptEl.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendPrompt(); } });
});

async function sendPrompt() {
  const promptEl = document.getElementById('prompt');
  const text = promptEl.value.trim();
  if (!text) return;
  appendMessage('user', text);
  promptEl.value = '';
  const container = document.getElementById('messages');
  container.scrollTop = container.scrollHeight;

  try {
    const res = await fetch('/api/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ prompt: text }) });
    const data = await res.json();
    if (data.assistant) appendMessage('assistant', data.assistant);
    else if (data.error) appendMessage('assistant', 'Error: ' + data.error);
  } catch (e) {
    appendMessage('assistant', 'Network error: ' + e.message);
  }
  container.scrollTop = container.scrollHeight;
}
