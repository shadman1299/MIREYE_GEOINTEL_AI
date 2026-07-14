const form = document.querySelector('#analysis-form');
const status = document.querySelector('#status');
const result = document.querySelector('#result');
const submitButton = form.querySelector('button[type="submit"]');

const escapeHtml = (value) => String(value).replace(/[&<>'"]/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[char]));

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  result.hidden = true;
  status.textContent = 'Fetching cited site signals from Mireye…';
  submitButton.disabled = true;
  submitButton.textContent = 'Evaluating…';
  const payload = {
    site_name: document.querySelector('#site_name').value,
    latitude: Number(document.querySelector('#latitude').value),
    longitude: Number(document.querySelector('#longitude').value),
  };
  try {
    const response = await fetch('/api/analyze', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload)});
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || 'Analysis failed.');
    status.textContent = '';
    const list = (items) => `<ul>${items.map(item => `<li>${escapeHtml(item)}</li>`).join('')}</ul>`;
    const evidence = data.evidence.map(item => `<li><strong>${escapeHtml(item.label)}:</strong> ${escapeHtml(item.value)}${item.source ? ` <span>(${escapeHtml(item.source)})</span>` : ''}${item.source_url ? ` <a href="${escapeHtml(item.source_url)}" target="_blank" rel="noreferrer">source</a>` : ''}</li>`).join('');
    result.innerHTML = `<div class="score"><strong>${data.score}</strong><span>/100</span></div><div><p class="eyebrow">${escapeHtml(data.verdict)}</p><h2>${escapeHtml(data.site_name)}</h2><p>${escapeHtml(data.summary)}</p></div><div class="columns"><article><h3>Strengths</h3>${list(data.strengths)}</article><article><h3>Validate before selecting</h3>${list(data.cautions)}</article></div><article><h3>Evidence and provenance</h3><ul>${evidence || '<li>No requested evidence was returned.</li>'}</ul></article>`;
    result.hidden = false;
  } catch (error) {
    status.textContent = error.message;
  } finally {
    submitButton.disabled = false;
    submitButton.textContent = 'Evaluate site';
  }
});
