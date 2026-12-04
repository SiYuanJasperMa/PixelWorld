/* The homepage image section follows its own HF feed, independently of video snapshots. */
(() => {
  const endpoint = 'https://huggingface.co/datasets/HuggingFriends/PixelWorld/resolve/main/live/image_benchmarks_progress.json';
  let busy = false;
  const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const number = value => value == null ? '—' : Number(value).toLocaleString('zh-CN');
  function score(model, benchmark) {
    const e = model.evaluation || {};
    if (e.state === 'complete' && e.score != null) return benchmark === 'omniphys' ? (Number(e.score) * 100).toFixed(2) + '%' : Number(e.score).toFixed(4);
    if (e.state === 'scoring') return '评分 ' + number(e.complete) + ' / ' + number(e.expected);
    return '待评分';
  }
  function render(data) {
    const container = document.getElementById('image-benchmarks');
    if (!container) return;
    const cards = data.benchmarks.filter(b => !b.historical).map(b => {
      const rows = b.models.map(m => {
        const c = m.counts || {};
        const note = m.generation_state === 'awaiting_delivery' ? '<div class="small muted">等待合作者交付</div>' : '';
        return '<tr><th>' + esc(m.label) + note + '</th><td><b>' + number(c.complete) + ' / ' + number(m.expected ?? b.full_cases) + '</b></td><td>' + number(c.running) + '</td><td>' + number(c.pending) + '</td><td>' + number(c.unverified) + '</td><td>' + esc(score(m, b.id)) + '</td></tr>';
      }).join('');
      return '<article><h3>' + esc(b.title) + '</h3><p>' + esc(b.description) + '</p><p class="small muted">正式范围 ' + number(b.full_cases) + ' 条 · 生成与评分进度分别列出</p><div class="table"><table><thead><tr><th>模型</th><th>成功 / 总数</th><th>运行</th><th>待生成</th><th>待核验</th><th>官方评分</th></tr></thead><tbody>' + rows + '</tbody></table></div><p><a href="image_benchmarks.html?benchmark=' + encodeURIComponent(b.id) + '">图片、代码与 Token 记录 →</a></p></article>';
    }).join('');
    container.innerHTML = '<h2>Image benchmarks · 新实验</h2><p class="muted">沿用 PixelWorld Codex harness；直接计算 RGB 像素。</p><p id="image-live-updated" class="small muted">图片数据更新：' + esc(new Date(data.updated_utc).toLocaleString('zh-CN')) + ' · 每 60 秒自动读取 HF</p><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px">' + cards + '</div>';
  }
  async function refresh() {
    if (busy) return;
    busy = true;
    try {
      const reply = await fetch(endpoint + '?_=' + Date.now(), {cache:'no-store'});
      if (!reply.ok) throw new Error('HTTP ' + reply.status);
      const data = await reply.json();
      if (data.schema !== 'pixelworld-image-benchmarks-v1') throw new Error('图片进度格式不匹配');
      render(data);
    } catch (error) {
      const stamp = document.getElementById('image-live-updated');
      if (stamp) stamp.textContent = '图片进度正在重试读取 HF：' + error.message;
    } finally { busy = false; }
  }
  refresh();
  setInterval(refresh, 60000);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) refresh(); });
})();
