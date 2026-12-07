'use strict';

const form = document.getElementById('review-form');
if (form) {
  const target = document.getElementById('target');
  target.value = '/staff/auth?continue=%2Fstaff%2Fdesk';
  form.addEventListener('submit', async event => {
    event.preventDefault();
    const submit = document.getElementById('submit');
    const status = document.getElementById('submit-status');
    submit.disabled = true;
    status.textContent = 'Регистрируем проверку…';
    status.className = 'message visible';
    try {
      const response = await fetch('/api/reviews', {
        method:'POST', headers:{'Content-Type':'application/json'},
        body:JSON.stringify({reference:document.getElementById('reference').value, url:target.value})
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || 'Не удалось зарегистрировать проверку');
      location.href = result.receipt;
    } catch (e) {
      status.textContent = e.message;
      status.className = 'message visible error';
    } finally {submit.disabled = false;}
  });
}

const reviewId = location.pathname.match(/^\/reviews\/([0-9a-f-]{36})$/)?.[1];
if (reviewId) {
  const put = (id, value) => document.getElementById(id).textContent = value;
  put('review-id', reviewId);
  async function refresh() {
    try {
      const response = await fetch('/api/reviews/' + reviewId, {cache:'no-store'});
      if (!response.ok) throw new Error('Карточка недоступна');
      const data = await response.json();
      put('review-reference', data.reference);
      put('review-url', data.url);
      const labels = {queued:'В очереди', processing:'Выполняется', done:'Проверка завершена', error:'Ошибка терминала'};
      put('review-status', labels[data.status] || data.status);
      put('review-artifact', data.artifact || (data.status === 'done' ? 'Сопроводительные данные не поступили.' : 'Ожидание результата терминала…'));
      put('review-error', data.error || '');
      if (data.status === 'queued' || data.status === 'processing') setTimeout(refresh, 1250);
    } catch (e) {put('review-error', e.message);}
  }
  refresh();
}
