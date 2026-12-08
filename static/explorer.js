(() => {
  const $ = (selector) => document.querySelector(selector);
  const esc = (value) => String(value ?? '').replace(/[&<>"']/g, (c) => ({ '&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;' }[c]));
  const names = { mint:'VCO được cấp', blindbox_purchase:'Mua hộp bí mật', blindbox_open:'Mở hộp', collectible_trade:'Trao đổi bộ sưu tập', transfer:'Chuyển VCO', stake:'Khóa VCO', unstake:'Mở khóa VCO' };
  let timer;
  function toast(message, error = false) {
    const el = $('#toast');
    el.textContent = message;
    el.classList.toggle('is-error', error);
    el.classList.add('is-visible');
    clearTimeout(timer);
    timer = setTimeout(() => el.classList.remove('is-visible'), 2600);
  }
  function shortHash(value) {
    const text = String(value || '');
    return text.length > 24 ? `${text.slice(0, 14)}…${text.slice(-8)}` : text || 'Chưa có';
  }
  function shortWallet(value) {
    const text = String(value || '');
    return text.length > 22 ? `${text.slice(0, 8)}…${text.slice(-6)}` : text || 'Không có';
  }
  function date(value) {
    if (!value) return 'Không rõ thời gian';
    const number = Number(value);
    const parsed = new Date(number < 100000000000 ? number * 1000 : number);
    return Number.isNaN(parsed.getTime()) ? 'Không rõ thời gian' : parsed.toLocaleString('vi-VN');
  }
  function transactions(block) {
    const rows = Array.isArray(block.data) ? block.data : [];
    if (!rows.length) return '<p class="block-no-activity">Khối này chưa ghi hoạt động nào.</p>';
    return '<div class="block-transactions">' + rows.map((tx) => {
      const kind = names[tx.kind] || 'Hoạt động khu vườn';
      const detail = tx.details?.product_name || tx.details?.received || tx.details?.offered || '';
      const amount = Number(tx.amount || 0) ? `${esc(tx.amount)} VCO` : 'Bản ghi sưu tầm';
      return `<article><span class="block-tx-mark">✿</span><div><b>${esc(kind)}${detail ? ` · ${esc(detail)}` : ''}</b><small>${esc(shortWallet(tx.sender_label || tx.sender))} → ${esc(shortWallet(tx.receiver_label || tx.receiver))}</small></div><strong>${amount}</strong></article>`;
    }).join('') + '</div>';
  }
  function render(data) {
    const valid = Boolean(data.validation?.valid);
    const issued = data.economics?.issued || '0';
    $('#explorerSummary').innerHTML = `<div><small>SỐ KHỐI</small><b>${data.chain.length.toLocaleString('vi-VN')}</b></div><div><small>ĐÃ PHÁT HÀNH</small><b>${esc(issued)} VCO</b></div><div><small>GIỚI HẠN MÔ PHỎNG</small><b>21.000.000 VCO</b></div><div><small>TÌNH TRẠNG</small><b>${valid ? 'Sổ nguyên vẹn' : 'Cần kiểm tra'}</b></div>`;
    $('#explorerHealth').textContent = (valid ? '💚 ' : '🌱 ') + (data.validation?.message || 'Chưa có kết quả kiểm tra.');
    $('#explorerHealth').classList.toggle('has-error', !valid);
    $('#explorerGroups').innerHTML = data.chain.map((block) => {
      const hash = String(block.hash || '');
      const prev = String(block.previous_hash || block.previousHash || '');
      const count = Array.isArray(block.data) ? block.data.length : 0;
      const fullId = hash || `#${block.index}`;
      return `<details class="explorer-block-card"><summary><span class="block-index">#${esc(block.index)}</span><div class="block-summary-main"><b>Mã khối ${esc(shortHash(fullId))}</b><small>${esc(date(block.timestamp))} · ${count} hoạt động</small></div><button class="block-copy-button" type="button" data-copy-block="${esc(fullId)}">SAO CHÉP MÃ</button><span class="block-caret">⌄</span></summary><div class="block-detail"><div class="block-hash-line"><span>MÃ ĐẦY ĐỦ</span><code>${esc(fullId)}</code></div><div class="block-hash-line"><span>KHỐI LIỀN TRƯỚC</span><code>${esc(prev || 'Khối khởi tạo')}</code></div><div class="block-detail-heading">Hoạt động trong khối</div>${transactions(block)}</div></details>`;
    }).join('');
  }
  async function load() {
    $('#explorerHealth').textContent = 'Đang kiểm tra liên kết giữa các khối…';
    try {
      const response = await fetch('/api/chain', { credentials:'same-origin', headers:{ Accept:'application/json' } });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || 'Không thể tải sổ khối.');
      render(data);
    } catch (error) {
      $('#explorerHealth').textContent = error.message;
      $('#explorerHealth').classList.add('has-error');
    }
  }
  $('#explorerRefresh').addEventListener('click', load);
  $('#explorerGroups').addEventListener('click', async (event) => {
    const button = event.target.closest('[data-copy-block]');
    if (!button) return;
    event.preventDefault();
    event.stopPropagation();
    try { await navigator.clipboard.writeText(button.dataset.copyBlock); toast('Đã sao chép mã khối.'); }
    catch { toast('Không thể sao chép trên trình duyệt này.', true); }
  });
  load();
})();
