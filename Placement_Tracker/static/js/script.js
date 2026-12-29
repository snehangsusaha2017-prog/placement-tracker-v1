(() => {
  const list = document.getElementById('questions-list');
  if (!list) return;

  const search = document.getElementById('question-search');
  const companyFilter = document.getElementById('company-filter');
  const roundFilter = document.getElementById('round-filter');
  const resultCount = document.getElementById('result-count');
  const updated = document.getElementById('last-updated');
  let questions = [];

  const escapeHtml = (value) => String(value ?? '').replace(/[&<>"']/g, (char) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  })[char]);

  function updateRoundOptions() {
    const selected = roundFilter.value;
    const rounds = [...new Set(questions.map((item) => item.round).filter(Boolean))].sort((a, b) => a.localeCompare(b));
    roundFilter.innerHTML = '<option value="">All rounds</option>' + rounds.map((round) =>
      `<option value="${escapeHtml(round)}">${escapeHtml(round)}</option>`
    ).join('');
    if (rounds.includes(selected)) roundFilter.value = selected;
  }

  function render() {
    const term = search.value.trim().toLowerCase();
    const company = companyFilter.value;
    const round = roundFilter.value;
    const filtered = questions.filter((item) =>
      (!company || item.company === company) &&
      (!round || item.round === round) &&
      (!term || `${item.company} ${item.round} ${item.question}`.toLowerCase().includes(term))
    );
    const groups = new Map();
    filtered.forEach((item) => {
      const key = `${item.company}\u0000${item.round}`;
      if (!groups.has(key)) groups.set(key, []);
      groups.get(key).push(item);
    });
    resultCount.textContent = `${filtered.length} question${filtered.length === 1 ? '' : 's'}`;
    if (!groups.size) {
      list.innerHTML = '<div class="empty-state">No questions match those filters yet.</div>';
      return;
    }
    list.innerHTML = [...groups.entries()].map(([key, items]) => {
      const [companyName, roundName] = key.split('\u0000');
      const initial = escapeHtml(companyName.trim().charAt(0).toUpperCase() || '•');
      return `<article class="question-group">
        <header class="group-head">
          <div class="group-company"><span class="company-avatar">${initial}</span><div><div class="group-title">${escapeHtml(companyName)}</div><div class="group-meta">${escapeHtml(roundName)}</div></div></div>
          <span class="count-badge">${items.length} question${items.length === 1 ? '' : 's'}</span>
        </header>
        <ol class="question-list">${items.map((item, index) => `<li><span class="question-number">${String(index + 1).padStart(2, '0')}</span><span class="question-text">${escapeHtml(item.question)}</span>${item.date ? `<time class="question-date">${escapeHtml(item.date)}</time>` : ''}</li>`).join('')}</ol>
      </article>`;
    }).join('');
  }

  async function refresh() {
    try {
      const response = await fetch('/api/questions', { headers: { Accept: 'application/json' } });
      if (response.status === 401) { window.location.assign('/login'); return; }
      if (!response.ok) throw new Error('Could not refresh questions');
      const data = await response.json();
      questions = Array.isArray(data.questions) ? data.questions : [];
      updateRoundOptions();
      render();
      updated.textContent = `Updated ${new Date().toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' })}`;
    } catch (error) {
      if (!questions.length) list.innerHTML = '<div class="empty-state">Could not load questions. Please refresh the page.</div>';
    }
  }

  search.addEventListener('input', render);
  companyFilter.addEventListener('change', render);
  roundFilter.addEventListener('change', render);
  refresh();
  window.setInterval(refresh, 15000);
})();
