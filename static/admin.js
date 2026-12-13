const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));
const csrfMeta = $('meta[name="csrf-token"]');
let csrfToken = csrfMeta?.content || '';
let catalog = [];
let ledgerDocument = null;
let rarityLabels = {};
let toastTimer = null;
const ADMIN_PRODUCT_PAGE_SIZE = 24;
let catalogPage = 0;

function escapeHtml(value) {
  return String(value ?? '').replace(/[&<>"']/g, (character) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  }[character]));
}

function showToast(message, error = false) {
  const element = $('#adminToast');
  if (!element) return;
  element.textContent = message;
  element.classList.toggle('is-error', error);
  element.classList.add('is-visible');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => element.classList.remove('is-visible'), 3000);
}

async function api(path, options = {}) {
  const method = (options.method || 'GET').toUpperCase();
  const headers = { Accept: 'application/json', ...(options.headers || {}) };
  const config = { credentials: 'same-origin', ...options, method, headers };
  if (options.body && typeof options.body !== 'string') {
    headers['Content-Type'] = 'application/json';
    config.body = JSON.stringify(options.body);
  }
  if (['POST', 'PUT', 'PATCH', 'DELETE'].includes(method)) headers['X-CSRF-Token'] = csrfToken;
  const response = await fetch(path, config);
  let result = {};
  try { result = await response.json(); } catch { /* show a useful generic error */ }
  if (!response.ok) throw new Error(result.error || 'Không thể hoàn thành thao tác.');
  return result;
}

function selectAdminView(view) {
  const names = { products: 'SẢN PHẨM', chain: 'SỔ CHUỖI KHỐI', accounts: 'TÀI KHOẢN' };
  $$('[data-admin-panel]').forEach((panel) => {
    const selected = panel.dataset.adminPanel === view;
    panel.hidden = !selected;
    panel.classList.toggle('is-visible', selected);
  });
  $$('.admin-nav-link').forEach((button) => button.classList.toggle('is-active', button.dataset.adminView === view));
  $('#adminBreadcrumb').textContent = names[view] || names.products;
  if (view === 'chain') loadLedger();
  if (view === 'accounts') loadAccounts();
}

function populateRaritySelects(rarities, chances) {
  const order = ['common', 'uncommon', 'rare', 'epic', 'legendary'];
  const rank = (key) => (order.indexOf(key) === -1 ? order.length : order.indexOf(key));
  const labels = Object.entries(rarities).sort(([a], [b]) => rank(a) - rank(b));
  rarityLabels = Object.fromEntries(labels.map(([key, value]) => [key, value.label]));
  const filter = $('#rarityFilter');
  const editor = $('#productRarity');
  if (filter) filter.innerHTML = '<option value="">Mọi độ hiếm</option>' + labels.map(([key, value]) => '<option value="' + escapeHtml(key) + '">' + escapeHtml(value.label) + '</option>').join('');
  if (editor) editor.innerHTML = labels.map(([key, value]) => '<option value="' + escapeHtml(key) + '">' + escapeHtml(value.label) + '</option>').join('');
  if ($('#rarityChips')) {
    $('#rarityChips').innerHTML = labels.map(([key, value]) => '<span class="rarity-chip rarity-' + escapeHtml(key) + '"><i></i>' + escapeHtml(value.label) + '<b>' + Number(chances[key] || 0).toFixed(2).replace(/0+$/, '').replace(/\.$/, '') + '%</b></span>').join('');
  }
}

function figureImageUrl(source) {
  const url = new URL(source || '/static/products/garden-custom.svg', window.location.href);
  url.searchParams.set('artwork', 'mochi-figure-200-v3');
  return url.pathname + url.search;
}

function renderProducts() {
  const query = ($('#productSearch')?.value || '').trim().toLocaleLowerCase('vi');
  const rarity = $('#rarityFilter')?.value || '';
  const status = $('#statusFilter')?.value || '';
  const activeWeight = catalog.filter((product) => product.active).reduce((sum, product) => sum + Number(product.drop_weight || 0), 0);
  const filtered = catalog.filter((product) => {
    const matchesText = !query || (product.name + ' ' + product.series + ' ' + product.description).toLocaleLowerCase('vi').includes(query);
    const matchesRarity = !rarity || product.rarity === rarity;
    const matchesStatus = status === '' || String(Number(product.active)) === status;
    return matchesText && matchesRarity && matchesStatus;
  });
  const pageCount = Math.max(1, Math.ceil(filtered.length / ADMIN_PRODUCT_PAGE_SIZE));
  catalogPage = Math.min(catalogPage, pageCount - 1);
  const start = catalogPage * ADMIN_PRODUCT_PAGE_SIZE;
  const visible = filtered.slice(start, start + ADMIN_PRODUCT_PAGE_SIZE);
  const end = Math.min(start + ADMIN_PRODUCT_PAGE_SIZE, filtered.length);
  $('#catalogShown').textContent = filtered.length ? 'HIỂN THỊ ' + (start + 1) + '–' + end + ' / ' + filtered.length : 'HIỂN THỊ 0 / 0';
  $('#catalogCount').textContent = catalog.length;
  $('#productGrid').innerHTML = visible.length ? visible.map((product) =>
    '<article class="admin-product-card ' + (product.active ? '' : 'is-hidden-product') + '">' +
      '<div class="product-card-top"><span class="product-series">' + escapeHtml(product.series) + '</span><span class="rarity-pill rarity-' + escapeHtml(product.rarity) + '">' + escapeHtml(rarityLabels[product.rarity] || product.rarity) + '</span></div>' +
      '<div class="admin-product-doll"><img src="' + escapeHtml(figureImageUrl(product.image_path)) + '" alt="Minh họa ' + escapeHtml(product.name) + '" loading="lazy"><span>' + (product.active && activeWeight ? (Number(product.drop_weight || 0) * 100 / activeWeight).toFixed(3).replace(/0+$/, '').replace(/\.$/, '') : '0') + '% lượt mở</span></div>' +
      '<div class="product-card-copy"><div><strong>' + escapeHtml(product.name) + '</strong><small>' + escapeHtml(product.id) + ' · ' + Number(product.owned_count || 0) + ' đã mở · hệ số ' + Number(product.drop_weight || 0) + '</small></div><button type="button" data-edit-product="' + escapeHtml(product.id) + '" aria-label="Chỉnh sửa ' + escapeHtml(product.name) + '">✎</button></div>' +
      '<span class="product-visibility">' + (product.active ? '● ĐANG BẬT' : '○ ĐÃ ẨN') + '</span>' +
    '</article>'
  ).join('') : '<div class="admin-empty">Không có sản phẩm nào khớp bộ lọc này.</div>';
  const pageLabel = $('#productPageSummary');
  const previous = $('#productPagePrevious');
  const next = $('#productPageNext');
  if (pageLabel) pageLabel.textContent = 'TRANG ' + (catalogPage + 1) + ' / ' + pageCount;
  if (previous) previous.disabled = catalogPage === 0;
  if (next) next.disabled = catalogPage >= pageCount - 1;
}

async function loadCatalog() {
  const result = await api('/admin/api/products');
  catalog = result.products;
  $('#productTotal').textContent = result.total;
  $('#productActive').textContent = result.active;
  $('#productOwned').textContent = result.owned_instances;
  $('#navProductCount').textContent = result.total;
  populateRaritySelects(result.rarities, result.rarity_chances || {});
  renderProducts();
}

function openProduct(product = null) {
  $('#productForm').reset();
  $('#productFormError').textContent = '';
  $('#productId').value = product?.id || '';
  $('#productDialogTitle').textContent = product ? 'Chỉnh sửa bạn nhỏ' : 'Thêm bạn nhỏ mới';
  $('#productName').value = product?.name || '';
  $('#productSeries').value = product?.series || 'Khu vườn Mochi';
  $('#productRarity').value = product?.rarity || 'common';
  $('#productDropWeight').value = product?.drop_weight ?? 50;
  $('#productDescription').value = product?.description || '';
  $('#productVisible').checked = product ? Boolean(product.active) : true;
  $('#archiveProduct')?.remove();
  $('#productDialog').showModal();
}

async function saveProduct(event) {
  event.preventDefault();
  const id = $('#productId').value;
  const body = {
    name: $('#productName').value.trim(),
    series: $('#productSeries').value.trim(),
    rarity: $('#productRarity').value,
    drop_weight: Number($('#productDropWeight').value),
    description: $('#productDescription').value.trim(),
    active: $('#productVisible').checked,
  };
  try {
    if (id) await api('/admin/api/products/' + encodeURIComponent(id), { method: 'PUT', body });
    else await api('/admin/api/products', { method: 'POST', body });
    $('#productDialog').close();
    await loadCatalog();
    showToast(id ? 'Đã lưu thay đổi sản phẩm.' : 'Đã thêm sản phẩm vào cửa hàng.');
  } catch (error) {
    $('#productFormError').textContent = error.message;
  }
}

async function archiveProduct(id) {
  if (!window.confirm('Ẩn sản phẩm khỏi những hộp mới? Vật phẩm đã sưu tầm vẫn được giữ lại.')) return;
  try {
    await api('/admin/api/products/' + encodeURIComponent(id), { method: 'DELETE' });
    $('#productDialog').close();
    await loadCatalog();
    showToast('Sản phẩm đã được ẩn khỏi cửa hàng.');
  } catch (error) { $('#productFormError').textContent = error.message; }
}

function highlightedJson(value) {
  const source = JSON.stringify(value, null, 2);
  const tokenPattern = /"(?:\\.|[^"\\])*"(?=\s*:)|"(?:\\.|[^"\\])*"|\b(?:true|false|null)\b|-?\b\d+(?:\.\d+)?\b/g;
  let result = '';
  let cursor = 0;
  for (const match of source.matchAll(tokenPattern)) {
    result += escapeHtml(source.slice(cursor, match.index));
    const token = match[0];
    const type = token.startsWith('"') ? (/\s*:/.test(source.slice(match.index + token.length, match.index + token.length + 8)) ? 'json-key' : 'json-string')
      : token === 'true' || token === 'false' ? 'json-boolean'
      : token === 'null' ? 'json-null' : 'json-number';
    result += '<span class="' + type + '">' + escapeHtml(token) + '</span>';
    cursor = match.index + token.length;
  }
  return result + escapeHtml(source.slice(cursor));
}

function sectionHint(key, value) {
  if (key === 'blocks') return (Array.isArray(value) ? value.length : 0) + ' khối · mở từng nhóm để xem giao dịch';
  if (key === 'wallets') return (Array.isArray(value) ? value.length : 0) + ' địa chỉ công khai';
  if (Array.isArray(value)) return value.length + ' mục';
  if (value && typeof value === 'object') return Object.keys(value).length + ' trường';
  return 'giá trị';
}

async function loadLedger() {
  try {
    ledgerDocument = await api('/admin/api/ledger');
    $('#chainBlocks').textContent = ledgerDocument.block_count.toLocaleString('vi-VN');
    $('#chainTransactions').textContent = ledgerDocument.transaction_count.toLocaleString('vi-VN');
    $('#chainIssued').textContent = ledgerDocument.monetary_model.issued + ' VCO';
    $('#ledgerHealth').innerHTML = ledgerDocument.validation.valid
      ? '<span>💚</span> ' + escapeHtml(ledgerDocument.validation.message)
      : '<span>🧸</span> ' + escapeHtml(ledgerDocument.validation.message);
    $('#ledgerHealth').classList.toggle('has-error', !ledgerDocument.validation.valid);
    $('#jsonSections').innerHTML = Object.entries(ledgerDocument).map(([key, value], index) =>
      '<details class="json-group" ' + (index < 3 ? 'open' : '') + '><summary><span class="json-caret">⌄</span><b>' + escapeHtml(key) + '</b><small>' + escapeHtml(sectionHint(key, value)) + '</small></summary><pre><code>' + highlightedJson(value) + '</code></pre></details>'
    ).join('');
  } catch (error) {
    $('#ledgerHealth').textContent = error.message;
    $('#ledgerHealth').classList.add('has-error');
  }
}

async function validateLedger() {
  try {
    const result = await api('/admin/api/ledger/validate', { method: 'POST', body: {} });
    showToast(result.message, !result.valid);
    await loadLedger();
  } catch (error) { showToast(error.message, true); }
}

async function copyLedger() {
  if (!ledgerDocument) return;
  try {
    await navigator.clipboard.writeText(JSON.stringify(ledgerDocument, null, 2));
    showToast('Đã sao chép JSON đã định dạng.');
  } catch { showToast('Không thể sao chép trong trình duyệt này.', true); }
}

function downloadLedger() {
  if (!ledgerDocument) return;
  const blob = new Blob([JSON.stringify(ledgerDocument, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = 'vietcoin-garden-ledger.json';
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

async function loadAccounts() {
  try {
    const result = await api('/admin/api/accounts');
    $('#accountCount').textContent = result.accounts.length + ' TÀI KHOẢN';
    $('#accountList').innerHTML = '<div class="account-row account-header"><span>NGƯỜI CHƠI</span><span>VAI TRÒ</span><span>VÍ</span><span>BỘ SƯU TẬP</span><span>THAM GIA</span></div>' +
      result.accounts.map((account) => '<div class="account-row"><span class="account-person"><i>' + [...account.username][0].toUpperCase() + '</i><b>' + escapeHtml(account.username) + '</b></span><span><em class="role-tag ' + (account.role === 'admin' ? 'is-admin' : '') + '">' + escapeHtml(account.role) + '</em></span><span>' + account.wallet_count + '</span><span>' + account.collection_count + '</span><span>' + new Date(account.created_at * 1000).toLocaleDateString('vi-VN') + '</span></div>').join('');
  } catch (error) {
    $('#accountList').innerHTML = '<div class="admin-empty">' + escapeHtml(error.message) + '</div>';
  }
}

async function logout() {
  try {
    await api('/admin/api/logout', { method: 'POST', body: {} });
    window.location.assign('/admin/login');
  } catch (error) { showToast(error.message, true); }
}

async function loginSubmit(event) {
  event.preventDefault();
  const form = event.currentTarget;
  const fields = new FormData(form);
  try {
    const result = await api('/admin/api/login', {
      method: 'POST',
      body: { username: fields.get('username'), password: fields.get('password') },
    });
    csrfToken = result.csrf_token;
    csrfMeta.content = csrfToken;
    window.location.assign('/admin/products');
  } catch (error) {
    $('#adminLoginMessage').textContent = error.message;
  }
}

async function setupSubmit(event) {
  event.preventDefault();
  const values = new FormData(event.currentTarget);
  try {
    const result = await api('/admin/api/setup', {
      method: 'POST',
      body: { username: values.get('username'), password: values.get('password') },
    });
    csrfToken = result.csrf_token;
    if (csrfMeta) csrfMeta.content = csrfToken;
    window.location.assign('/admin/products');
  } catch (error) {
    $('#adminLoginMessage').textContent = error.message;
  }
}

if ($('#adminLoginForm')) {
  $('#adminLoginForm').addEventListener('submit', loginSubmit);
} else if ($('#adminSetupForm')) {
  $('#adminSetupForm').addEventListener('submit', setupSubmit);
} else {
  $$('.admin-nav-link').forEach((button) => button.addEventListener('click', () => selectAdminView(button.dataset.adminView)));
  $('#productSearch').addEventListener('input', () => { catalogPage = 0; renderProducts(); });
  $('#rarityFilter').addEventListener('change', () => { catalogPage = 0; renderProducts(); });
  $('#statusFilter').addEventListener('change', () => { catalogPage = 0; renderProducts(); });
  $('#productPagePrevious').addEventListener('click', () => { catalogPage = Math.max(0, catalogPage - 1); renderProducts(); });
  $('#productPageNext').addEventListener('click', () => { catalogPage += 1; renderProducts(); });
  $('#productForm').addEventListener('submit', saveProduct);
  $('#addProductButton').addEventListener('click', () => openProduct());
  $('#closeProductDialog').addEventListener('click', () => $('#productDialog').close());
  $('#adminLogout').addEventListener('click', logout);
  $('#validateLedger').addEventListener('click', validateLedger);
  $('#copyJson').addEventListener('click', copyLedger);
  $('#downloadJson').addEventListener('click', downloadLedger);
  document.addEventListener('click', (event) => {
    const button = event.target.closest('[data-edit-product]');
    if (button) {
      const product = catalog.find((item) => item.id === button.dataset.editProduct);
      if (product) {
        openProduct(product);
        const oldDelete = $('#archiveProduct');
        if (oldDelete) oldDelete.remove();
        const archive = document.createElement('button');
        archive.type = 'button';
        archive.id = 'archiveProduct';
        archive.className = 'admin-button danger';
        archive.textContent = 'ẨN SẢN PHẨM';
        archive.addEventListener('click', () => archiveProduct(product.id));
        $('#productForm').insertBefore(archive, $('#productFormError'));
      }
    }
  });
  api('/admin/api/session').then((result) => {
    csrfToken = result.csrf_token || csrfToken;
    if (csrfMeta && result.csrf_token) csrfMeta.content = result.csrf_token;
    $('#adminName').textContent = result.user.username;
    return loadCatalog();
  }).then(() => selectAdminView(document.body.dataset.adminView || 'products'))
    .catch(() => window.location.assign('/admin/login'));
}
