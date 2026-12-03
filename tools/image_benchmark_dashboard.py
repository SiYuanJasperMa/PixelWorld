"""Render public image-benchmark progress beside the existing video suite."""
from html import escape


def render_section(status):
    report = status.get('image_benchmarks') or {}
    cards = []
    for bench in report.get('benchmarks', []):
        if bench.get('historical'):
            continue
        rows = []
        for model in bench.get('models', []):
            counts = model.get('counts', {})
            rows.append(
                '<tr><th>' + escape(model['label']) + '</th><td>'
                + str(counts.get('complete', 0)) + ' / ' + str(model.get('expected', model.get('smoke_total', 1)))
                + '</td><td>' + str(counts.get('running', 0)) + '</td><td>'
                + str(counts.get('pending', 0)) + '</td><td>'
                + str(counts.get('unverified', 0)) + '</td></tr>')
        cards.append(
            '<article><h3>' + escape(bench['title']) + '</h3><p>'
            + escape(bench['description']) + '</p><p class="small muted">正式范围 '
            + str(bench['full_cases']) + ' 条 · ' + ('全量生成中' if report.get('mode') == 'full' else '历史 smoke') + ' · 官方评分待进行</p>'
            + '<div class="table"><table><thead><tr><th>模型</th><th>成功 / 总数</th>'
            + '<th>运行</th><th>待生成</th><th>待核验</th></tr></thead><tbody>'
            + ''.join(rows) + '</tbody></table></div><p><a href="image_benchmarks.html?benchmark='
            + escape(bench['id'], quote=True) + '">图片、代码与 Token 记录 →</a></p></article>')
    if not cards:
        return ''
    return ('<section id="image-benchmarks"><h2>Image benchmarks · 新实验</h2>'
            '<p class="muted">沿用 PixelWorld Codex harness；直接计算 RGB 像素。'
            '进度与图片从 HF 更新。</p>'
            '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px">'
            + ''.join(cards) + '</div></section>')
