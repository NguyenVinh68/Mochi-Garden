(() => {
  'use strict';

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));
  const escapeHtml = (value) => String(value ?? '').replace(/[&<>"']/g, (character) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  }[character]));
  const rarityNames = { common: 'Mầm non', uncommon: 'Lá non', rare: 'Nụ hoa', epic: 'Hoa nở', legendary: 'Tinh tú' };
  const rarityOrder = ['common', 'uncommon', 'rare', 'epic', 'legendary'];
  const SHOP_PAGE_SIZE = 20;
  function productImageUrl(source) {
    const url = new URL(source || '/static/products/garden-001.svg', window.location.href);
    url.searchParams.set('artwork', 'mochi-figure-card-v2');
    return url.pathname + url.search;
  }
  const csrfMeta = $('meta[name="csrf-token"]');
  const authView = $('#authView');
  const workspace = $('#workspace');
  let csrfToken = csrfMeta?.content || '';
  let dashboard = null;
  let catalog = [];
  let collection = [];
  let listings = [];
  let myListings = [];
  let rarityChances = { common: 70, uncommon: 20, rare: 7, epic: 2, legendary: 1 };
  let shopPage = 0;
  let collectionRarity = '';
  let offeredInstanceId = '';
  let currentView = 'overview';
  let toastTimer = 0;

  function coin(value) {
    const raw = String(value ?? '0');
    const [integer = '0', fraction = ''] = raw.split('.');
    const grouped = (integer.replace(/\B(?=(\d{3})+(?!\d))/g, '.') || '0');
    const trimmed = fraction.slice(0, 8).replace(/0+$/, '');
    return grouped + (trimmed ? ',' + trimmed : '');
  }

  function dateLabel(seconds) {
    if (!seconds) return 'vừa đây';
    return new Date(Number(seconds) * 1000).toLocaleString('vi-VN', { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' });
  }

  function showToast(message, isError = false) {
    const toast = $('#toast');
    if (!toast) return;
    toast.textContent = message;
    toast.classList.toggle('is-error', isError);
    toast.classList.add('is-visible');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove('is-visible'), 3200);
  }

  function setCsrf(value) {
    if (!value) return;
    csrfToken = value;
    if (csrfMeta) csrfMeta.content = value;
  }

  async function api(path, options = {}) {
    const method = String(options.method || 'GET').toUpperCase();
    const headers = { Accept: 'application/json', ...(options.headers || {}) };
    const config = { credentials: 'same-origin', ...options, method, headers };
    if (options.body && typeof options.body !== 'string') {
      headers['Content-Type'] = 'application/json';
      config.body = JSON.stringify(options.body);
    }
    if (['POST', 'PUT', 'PATCH', 'DELETE'].includes(method)) headers['X-CSRF-Token'] = csrfToken;
    const response = await fetch(path, config);
    let body = {};
    try { body = await response.json(); } catch { /* handled by friendly error */ }
    if (response.status === 401 && path.startsWith('/api/')) {
      showAuth('login');
      throw new Error(body.error || 'Phiên đăng nhập đã kết thúc.');
    }
    if (!response.ok) throw new Error(body.error || 'Chưa thể hoàn thành thao tác.');
    return body;
  }

  function showAuth(mode = 'login') {
    if (workspace) workspace.hidden = true;
    if (authView) authView.hidden = false;
    selectAuthMode(mode);
  }

  function selectAuthMode(mode) {
    const register = mode === 'register';
    const loginForm = $('#loginForm');
    const registerForm = $('#registerForm');
    if (!loginForm || !registerForm) return;
    loginForm.hidden = register;
    registerForm.hidden = !register;
    $('#authTitle').innerHTML = register ? 'Trồng một<br>khu vườn nhỏ.' : 'Mở cổng<br>vào khu vườn.';
    $('#authSubline').textContent = register
      ? 'Ví đầu tiên có 5 VCO, đủ mua năm chiếc hộp.'
      : 'Đăng nhập để gặp lại những người bạn đang chờ.';
    $('#authMessage').textContent = '';
    $('#authMessage').classList.remove('is-good');
    $$('[data-auth-mode]').forEach((button) => {
      const selected = button.dataset.authMode === mode;
      button.classList.toggle('is-selected', selected);
      button.setAttribute('aria-selected', String(selected));
    });
  }

  function setView(name) {
    const available = ['overview', 'shop', 'collection', 'trades', 'guide'];
    if (!available.includes(name)) return;
    currentView = name;
    $$('[data-panel]').forEach((panel) => {
      const active = panel.dataset.panel === name;
      panel.hidden = !active;
      panel.classList.toggle('is-visible', active);
    });
    $$('.nav-button').forEach((button) => button.classList.toggle('is-active', button.dataset.view === name));
    document.querySelectorAll('[data-view]').forEach((button) => {
      if (!button.classList.contains('nav-button')) button.classList.toggle('is-active', button.dataset.view === name);
    });
    if (name === 'shop') loadShop();
    if (name === 'collection') loadCollection();
    if (name === 'trades') loadTrades();
    document.dispatchEvent(new CustomEvent('mochi:view', { detail: name }));
  }

  function enterWorkspace(user) {
    if (authView) authView.hidden = true;
    if (workspace) workspace.hidden = false;
    $('#userName').textContent = user.username;
    $('#userInitial').textContent = [...user.username][0]?.toUpperCase() || '♡';
    const adminPortalLink = $('#adminPortalLink');
    if (adminPortalLink) adminPortalLink.hidden = user.role !== 'admin';
    $('#welcomeName').textContent = user.username;
    if ($('#weekdayStamp')) $('#weekdayStamp').textContent = new Date().toLocaleDateString('vi-VN', { weekday: 'long' }).toUpperCase();
    $('#todayStamp').textContent = new Date().toLocaleDateString('vi-VN', { day: '2-digit', month: 'long', year: 'numeric' }).toUpperCase();
    setView(currentView);
  }

  function updateWalletBits(data) {
    const active = data.active_wallet;
    if (!active) return;
    $('#headerBalance').textContent = coin(active.balance);
    $('#walletBalance').textContent = coin(active.balance);
    $('#walletAddress').textContent = active.address;
    $('#walletSelect').innerHTML = data.wallets.map((wallet) => `<option value="${escapeHtml(wallet.address)}"${wallet.address === active.address ? ' selected' : ''}>${escapeHtml(wallet.label)}</option>`).join('');
    const qr = $('#activeQr');
    qr.replaceChildren();
    if (typeof window.QRCode === 'function') {
      new window.QRCode(qr, { text: active.address, width: 56, height: 56, colorDark: '#644c62', colorLight: '#fffdf9', correctLevel: window.QRCode.CorrectLevel.M });
    } else qr.textContent = '♡';
    $('#overviewBoxCount').textContent = data.blindboxes;
    $('#shopBoxCount').textContent = data.blindboxes;
    $('#walletStaked').textContent = coin(active.staked);
    $('#stakeDialogBalance').textContent = `${coin(active.staked)} VCO`;
    if ($('#sendDialogBalance')) $('#sendDialogBalance').textContent = `${coin(active.balance)} VCO`;
    $('#collectionCount').textContent = `${data.collection_count} người bạn`;
    $('#collectionBigCount').innerHTML = `${String(data.collection_count).padStart(2, '0')} <span>BẠN</span>`;
  }

  function rarityChip(key, count, isChance = false) {
    const value = isChance ? (rarityChances[key] ?? 0) + '%' : (count ?? 0);
    return `<span class="rarity-chip rarity-${key}"><i></i>${rarityNames[key]}<b>${value}</b></span>`;
  }

  function renderOverview(data) {
    $('#collectionPreview').innerHTML = data.collection_preview.length
      ? data.collection_preview.map((item) => `<span class="mini-friend rarity-${escapeHtml(item.rarity)}" title="${escapeHtml(item.name)}"><img src="${escapeHtml(productImageUrl(item.image_path))}" alt="" loading="lazy"></span>`).join('')
      : '<span class="mini-empty">Mở hộp đầu tiên để gặp bạn mới ♡</span>';
    $('#rarityPreview').innerHTML = Object.keys(rarityNames).map((key) => `<div class="rarity-preview-row"><span><i class="rarity-dot rarity-${key}"></i>${rarityNames[key]}</span><b>${rarityChances[key] ?? 0}%</b></div>`).join('');
    const valid = data.network.valid;
    const networkStatus = $('#homeNetworkStatus');
    if (networkStatus) {
      networkStatus.textContent = valid ? 'Sổ ghi đang nguyên vẹn' : 'Sổ ghi cần xem lại';
      networkStatus.classList.toggle('is-error', !valid);
    }
    if ($('#homeNetworkBlocks')) $('#homeNetworkBlocks').textContent = data.network.blocks.toLocaleString('vi-VN');
    if ($('#homeNetworkIssued')) $('#homeNetworkIssued').textContent = `${coin(data.network.issued)} VCO`;
    $('#recentActivity').innerHTML = data.history.length
      ? data.history.slice(0, 6).map((tx) => {
        const kindText = ({ mint: 'VCO khởi đầu', blindbox_purchase: 'Mua blindbox', blindbox_open: `Mở hộp · ${tx.details?.product_name || 'người bạn mới'}`, collectible_trade: 'Trao đổi bộ sưu tập', transfer: 'Gửi VCO' })[tx.kind] || 'Hoạt động trong vườn';
        const amount = (tx.amount !== undefined && String(tx.amount) !== '0' && String(tx.amount) !== '0.00000000')
          ? `${coin(tx.amount)} VCO`
          : (tx.kind === 'blindbox_open' ? escapeHtml(tx.details?.rarity ? rarityNames[tx.details.rarity] : 'Vật phẩm') : 'Món đồ');
        return `<article class="activity-row"><span class="activity-icon">${tx.kind === 'blindbox_open' ? '🎁' : tx.kind === 'collectible_trade' ? '💌' : '🪙'}</span><div><b>${escapeHtml(kindText)}</b><small>${escapeHtml(dateLabel(tx.timestamp))} · khối #${tx.block}</small></div><strong>${amount}</strong></article>`;
      }).join('')
      : '<div class="empty-state">Chưa có hoạt động. Ghé cửa hàng để bắt đầu nhé.</div>';
  }

  function renderWalletCards(data) {
    $('#walletSelect').value = data.active_wallet.address;
    $('#walletCountLabel').textContent = `${data.wallets.length} ví của bạn`;
    $('#walletList').innerHTML = data.wallets.map((wallet, index) => `<article class="wallet-list-card${wallet.address === data.active_wallet.address ? ' is-active' : ''}"><span class="wallet-number">${String(index + 1).padStart(2, '0')}</span><div class="wallet-list-main"><b>${escapeHtml(wallet.label)}</b><code>${escapeHtml(wallet.address)}</code><small>${wallet.boxes} hộp · ${wallet.collectibles} người bạn</small></div><div class="wallet-list-total"><b>${coin(wallet.balance)} VCO</b>${wallet.address === data.active_wallet.address ? '<span>ĐANG CHỌN</span>' : `<button type="button" data-select-wallet="${escapeHtml(wallet.address)}">Chọn ví</button>`}</div></article>`).join('');
  }

  function renderAll(data) {
    dashboard = data;
    rarityChances = data.rarity_chances || rarityChances;
    $('#userName').textContent = data.user.username;
    $('#userInitial').textContent = [...data.user.username][0]?.toUpperCase() || '♡';
    $('#welcomeName').textContent = data.user.username;
    updateWalletBits(data);
    renderOverview(data);
    renderWalletCards(data);
    if (currentView === 'collection') renderCollection();
    document.dispatchEvent(new CustomEvent('mochi:dashboard', { detail: data }));
  }

  async function refreshDashboard() {
    const data = await api('/api/dashboard');
    renderAll(data);
    return data;
  }

  async function loadShop() {
    try {
      const data = await api('/api/shop');
      catalog = data.products;
      rarityChances = data.rarity_chances;
      $('#shopBoxCount').textContent = data.box_count;
      $('#shopCatalogCount').textContent = `${catalog.length} MẪU`;
      const select = $('#shopRarityFilter');
      const old = select.value;
      select.innerHTML = '<option value="">Mọi độ hiếm</option>' + rarityOrder.map((key) => `<option value="${key}">${rarityNames[key]}</option>`).join('');
      select.value = old;
      renderShopProducts(true);
      renderOverview(dashboard || { collection_preview: [], collection_count: 0, history: [], network: { valid: true, blocks: 1, issued: '0' } });
    } catch (error) { showToast(error.message, true); }
  }

  function renderShopProducts(resetPage = false) {
    if (!$('#shopProductGrid')) return;
    if (resetPage) shopPage = 0;
    const q = $('#shopSearch').value.trim().toLocaleLowerCase('vi');
    const rarity = $('#shopRarityFilter').value;
    const products = catalog.filter((product) => (!rarity || product.rarity === rarity) && (!q || `${product.name} ${product.series} ${product.description}`.toLocaleLowerCase('vi').includes(q)));
    const pageCount = Math.max(1, Math.ceil(products.length / SHOP_PAGE_SIZE));
    shopPage = Math.min(shopPage, pageCount - 1);
    const visible = products.slice(shopPage * SHOP_PAGE_SIZE, (shopPage + 1) * SHOP_PAGE_SIZE);
    $('#shopShownCount').textContent = products.length ? `Mẫu ${shopPage * SHOP_PAGE_SIZE + 1}–${Math.min((shopPage + 1) * SHOP_PAGE_SIZE, products.length)} / ${products.length}` : 'Không có mẫu phù hợp';
    $('#shopProductGrid').innerHTML = visible.length ? visible.map((product) => `<article class="garden-product-card rarity-${escapeHtml(product.rarity)}"><div class="product-art"><img src="${escapeHtml(productImageUrl(product.image_path))}" alt="Minh họa ${escapeHtml(product.name)}" loading="lazy"><span class="product-number">${escapeHtml(product.id.replace('garden-', '#'))}</span></div><div class="product-copy"><span class="rarity-pill rarity-${escapeHtml(product.rarity)}">${rarityNames[product.rarity]}</span><h3>${escapeHtml(product.name)}</h3><p>${escapeHtml(product.description)}</p><small>${escapeHtml(product.series)}</small></div></article>`).join('') : '<div class="empty-state">Không tìm thấy bạn nhỏ theo từ khóa này.</div>';
    $('#shopPageLabel').textContent = `TRANG ${shopPage + 1} / ${pageCount}`;
    $('#shopPrevPage').disabled = shopPage === 0;
    $('#shopNextPage').disabled = shopPage >= pageCount - 1;
  }

  async function loadCollection() {
    try {
      const data = await api('/api/collection');
      collection = [...(data.items || []), ...(data.legacy_items || [])];
      if (!rarityOrder.includes(collectionRarity)) collectionRarity = '';
      $('#collectionRarityChips').innerHTML = rarityOrder.map((key) => `<button type="button" class="rarity-chip rarity-${key} ${collectionRarity === key ? 'is-selected' : ''}" data-collection-rarity="${key}"><i></i>${rarityNames[key]}<b>${data.rarity_counts[key] || 0}</b></button>`).join('');
      renderCollection();
    } catch (error) { showToast(error.message, true); }
  }

  function renderCollection() {
    if (!$('#collectionGrid')) return;
    const items = collection.filter((item) => !collectionRarity || item.rarity === collectionRarity);
    $('#collectionBigCount').innerHTML = `${String(collection.length).padStart(2, '0')} <span>BẠN</span>`;
    $('#collectionGrid').innerHTML = items.length ? items.map((item) => `<article class="collection-item rarity-${escapeHtml(item.rarity)}"><div class="collection-art"><img src="${escapeHtml(productImageUrl(item.image_path))}" alt="Minh họa ${escapeHtml(item.name)}" loading="lazy"></div><div class="collection-item-copy"><span class="rarity-pill rarity-${escapeHtml(item.rarity)}">${rarityNames[item.rarity]}</span><h3>${escapeHtml(item.name)}</h3><small>${escapeHtml(item.series || 'Khu vườn Mochi')}</small><code>${escapeHtml(item.instance_id)}</code><small>${item.is_listed ? 'ĐANG CHỜ NGƯỜI NHẬN' : item.legacy ? 'Được giữ lại từ phiên bản trước' : `Gặp nhau · ${escapeHtml(dateLabel(item.acquired_at))}`}</small></div>${item.legacy ? '<span class="legacy-retained">ĐÃ GIỮ LẠI ♡</span>' : `<button type="button" class="button button-soft" data-list-item="${escapeHtml(item.instance_id)}" ${item.is_listed ? 'disabled' : ''}>${item.is_listed ? 'ĐANG ĐĂNG ĐỔI' : 'ĐĂNG TRAO ĐỔI 💌'}</button>`}</article>`).join('') : `<div class="empty-state collection-empty">${collectionRarity ? `Chưa có bạn nhỏ độ hiếm ${rarityNames[collectionRarity]}.` : 'Bộ sưu tập đang đợi người bạn đầu tiên. Mua một hộp ở cửa hàng nhé! 🎁'}</div>`;
  }

  async function loadTrades() {
    try {
      const [tradeData, collectionData] = await Promise.all([api('/api/trades'), api('/api/collection')]);
      listings = tradeData.listings || [];
      myListings = tradeData.my_listings || [];
      collection = collectionData.items || [];
      renderTrades();
    } catch (error) { showToast(error.message, true); }
  }

  function renderTrades() {
    const grid = $('#tradeListingGrid');
    if (!grid) return;
    const open = listings.filter((listing) => listing.seller_id !== dashboard?.user.id);
    grid.innerHTML = open.length ? open.map((listing) => `<article class="trade-card rarity-${escapeHtml(listing.rarity)}"><div class="trade-item-art"><img src="${escapeHtml(productImageUrl(listing.image_path))}" alt="Minh họa ${escapeHtml(listing.name)}" loading="lazy"></div><div class="trade-card-copy"><span class="rarity-pill rarity-${escapeHtml(listing.rarity)}">${rarityNames[listing.rarity]}</span><h3>${escapeHtml(listing.name)}</h3><p>${escapeHtml(listing.seller_name)} đang tìm <b>${escapeHtml(listing.desired_rarity ? rarityNames[listing.desired_rarity] : 'bất kỳ độ hiếm nào')}</b></p><span class="listing-status status-open">ĐANG MỞ · CÓ THỂ NHẬN</span><small>${escapeHtml(dateLabel(listing.created_at))}</small><button class="button button-berry" type="button" data-accept-listing="${escapeHtml(listing.listing_id)}">CHỌN MÓN ĐỂ ĐỔI ↗</button></div></article>`).join('') : '<div class="empty-state collection-empty">Chưa có tin trao đổi mới. Bạn có thể đăng món của mình từ Bộ sưu tập. 💌</div>';
    $('#myTradeListings').innerHTML = myListings.length ? myListings.map((listing) => {
      const state = { open: ['ĐANG CHỜ NGƯỜI NHẬN', 'status-open'], completed: ['ĐÃ TRAO ĐỔI THÀNH CÔNG', 'status-complete'], cancelled: ['ĐÃ GỠ TIN', 'status-cancelled'] }[listing.status] || ['ĐÃ ĐÓNG', 'status-cancelled'];
      return `<article class="my-trade-row"><img src="${escapeHtml(productImageUrl(listing.image_path))}" alt="" loading="lazy"><div><b>${escapeHtml(listing.name)}</b><small>${listing.desired_rarity ? `Đang tìm · ${escapeHtml(rarityNames[listing.desired_rarity])}` : 'Nhận mọi độ hiếm'} · ${escapeHtml(dateLabel(listing.created_at))}</small></div><span class="listing-status ${state[1]}">${state[0]}</span>${listing.status === 'open' ? `<button class="button button-soft" type="button" data-cancel-listing="${escapeHtml(listing.listing_id)}">GỠ TIN</button>` : ''}</article>`;
    }).join('') : '<div class="trade-status-empty">Tin bạn đăng sẽ hiện ở đây cùng trạng thái mới nhất.</div>';
  }

  function setDialogOpen(dialog, open = true) {
    if (!dialog) return;
    if (open && !dialog.open) dialog.showModal();
    else if (!open && dialog.open) dialog.close();
  }

  let openingBox = false;
  async function openBox() {
    if (openingBox) return;
    if (!dashboard?.blindboxes) {
      showToast('Bạn chưa có hộp nào. Ghé cửa hàng để mua nhé!', true);
      setView('shop');
      return;
    }
    const button = $('#openBoxButton');
    if (button) button.disabled = true;
    openingBox = true;
    try {
      const result = await api('/api/boxes/open', { method: 'POST', body: {} });
      await refreshDashboard();
      if (currentView === 'collection') await loadCollection();
      $('#revealedImage').src = productImageUrl(result.product.image_path);
      $('#revealedImage').alt = `Minh họa ${result.product.name}`;
      $('#revealedName').textContent = result.product.name;
      $('#revealedDescription').textContent = result.product.description;
      const pill = $('#revealedRarity');
      pill.textContent = rarityNames[result.product.rarity];
      pill.className = `rarity-pill rarity-${result.product.rarity}`;
      $('#revealedSerial').textContent = `MÃ SƯU TẦM · ${result.product.instance_id}`;
      document.dispatchEvent(new CustomEvent('mochi:reveal', { detail: result.product }));
      setDialogOpen($('#revealDialog'));
    } catch (error) { showToast(error.message, true); }
    finally { openingBox = false; if (button) button.disabled = false; }
  }

  async function buyBox() {
    const button = $('#buyBoxButton');
    if (button?.disabled) return;
    if (button) button.disabled = true;
    try {
      const result = await api('/api/boxes/buy', { method: 'POST', body: {} });
      await refreshDashboard();
      $('#shopBoxCount').textContent = result.box_count;
      showToast(`Đã thêm một blindbox · ${coin(result.price)} VCO.`);
    } catch (error) { showToast(error.message, true); }
    finally { if (button) button.disabled = false; }
  }

  async function submitAuth(event, mode) {
    event.preventDefault();
    const form = event.currentTarget;
    const message = $('#authMessage');
    message.textContent = 'Đang mở cổng khu vườn…';
    message.classList.remove('is-good');
    const values = new FormData(form);
    try {
      const result = await api('/api/auth/' + mode, { method: 'POST', body: { username: values.get('username'), password: values.get('password') } });
      setCsrf(result.csrf_token);
      form.reset?.();
      enterWorkspace(result.user);
      await refreshDashboard();
      showToast(mode === 'register' ? 'Ví mới đã sẵn sàng · có thể mua năm hộp.' : 'Chào mừng bạn quay lại khu vườn.');
    } catch (error) { message.textContent = error.message; }
  }

  async function createWallet(event) {
    event.preventDefault();
    const form = event.currentTarget;
    try {
      await api('/api/wallets', { method: 'POST', body: { label: $('#newWalletLabel').value.trim() } });
      setDialogOpen($('#walletDialog'), false);
      form.reset?.();
      await refreshDashboard();
      showToast('Ví mới đã được thêm.');
    } catch (error) { showToast(error.message, true); }
  }

  async function sendCoin(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const button = $('#sendCoinButton');
    if (button) button.disabled = true;
    try {
      const result = await api('/api/transactions', { method: 'POST', body: { receiver: $('#sendReceiver').value.trim(), amount: $('#sendAmount').value } });
      form.reset?.();
      setDialogOpen($('#sendDialog'), false);
      await refreshDashboard();
      showToast(`Đã gửi ${coin(result.amount)} VCO.`);
    } catch (error) { showToast(error.message, true); }
    finally { if (button) button.disabled = false; }
  }

  async function changeStake(route, verb) {
    const button = route === '/api/stake' ? $('#stakeVcoButton') : $('#unstakeVcoButton');
    if (button) button.disabled = true;
    try {
      const result = await api(route, { method: 'POST', body: { amount: $('#stakeAmount').value } });
      $('#stakeForm').reset?.();
      await refreshDashboard();
      showToast(`${verb} thành công · đang stake ${coin(result.staked)} VCO.`);
    } catch (error) { showToast(error.message, true); }
    finally { if (button) button.disabled = false; }
  }

  async function listItem(instanceId) {
    if (!collection.length) await loadCollection();
    const item = collection.find((entry) => entry.instance_id === instanceId);
    if (!item) return;
    $('#listingInstanceId').value = instanceId;
    $('#desiredRarity').innerHTML = '<option value="">Bất kỳ độ hiếm nào</option>' + rarityOrder.map((key) => `<option value="${key}">${rarityNames[key]}</option>`).join('');
    setDialogOpen($('#listItemDialog'));
  }

  async function createListing(event) {
    event.preventDefault();
    try {
      await api('/api/trades/list', { method: 'POST', body: { instance_id: $('#listingInstanceId').value, desired_rarity: $('#desiredRarity').value || null } });
      setDialogOpen($('#listItemDialog'), false);
      await loadCollection();
      await loadTrades();
      showToast('Tin trao đổi đã được đăng lên bảng.');
    } catch (error) { showToast(error.message, true); }
  }

  function openAcceptTrade(listingId) {
    const listing = listings.find((item) => item.listing_id === listingId);
    if (!listing) return;
    const eligible = collection.filter((item) => !item.is_listed && !item.legacy && (!listing.desired_rarity || item.rarity === listing.desired_rarity));
    if (!eligible.length) {
      showToast(listing.desired_rarity ? `Bạn cần một món độ hiếm ${rarityNames[listing.desired_rarity]} để đổi.` : 'Bạn cần có ít nhất một món chưa đăng trao đổi.', true);
      return;
    }
    $('#acceptListingId').value = listingId;
    offeredInstanceId = '';
    $('#offerInstanceId').value = '';
    $('#offerCollectionGrid').innerHTML = eligible.map((item) => `<button class="offer-item-card" type="button" data-offer-item="${escapeHtml(item.instance_id)}"><img src="${escapeHtml(productImageUrl(item.image_path))}" alt="" loading="lazy"><span class="rarity-pill rarity-${escapeHtml(item.rarity)}">${rarityNames[item.rarity]}</span><b>${escapeHtml(item.name)}</b></button>`).join('');
    $('#confirmTradeButton').disabled = true;
    $('#wantedRarityNote').textContent = `Đổi một món của bạn lấy ${listing.name} · Không sử dụng coin.`;
    setDialogOpen($('#acceptTradeDialog'));
  }

  async function acceptTrade(event) {
    event.preventDefault();
    if (!offeredInstanceId) { showToast('Hãy chọn một vật phẩm trong bộ sưu tập của bạn.', true); return; }
    try {
      const result = await api('/api/trades/accept', { method: 'POST', body: { listing_id: $('#acceptListingId').value, offered_instance_id: offeredInstanceId } });
      setDialogOpen($('#acceptTradeDialog'), false);
      await Promise.all([loadCollection(), loadTrades(), refreshDashboard()]);
      showToast(`Đã đổi ${result.offered} lấy ${result.received}.`);
    } catch (error) { showToast(error.message, true); }
  }

  async function cancelListing(listingId) {
    try {
      await api('/api/trades/cancel', { method: 'POST', body: { listing_id: listingId } });
      await loadTrades();
      await loadCollection();
      showToast('Tin đã được gỡ khỏi bảng trao đổi.');
    } catch (error) { showToast(error.message, true); }
  }

  async function logout() {
    if (!window.confirm('Bạn muốn khép cổng khu vườn và đăng xuất?')) return;
    try {
      const result = await api('/api/auth/logout', { method: 'POST', body: {} });
      setCsrf(result.csrf_token);
      dashboard = null;
      showAuth('login');
      showToast('Bạn đã đăng xuất. Hẹn gặp lại nhé!');
    } catch (error) { showToast(error.message, true); }
  }

  async function changeWallet(address) {
    try {
      await api('/api/wallets/active', { method: 'POST', body: { address } });
      await refreshDashboard();
      if (currentView === 'collection') await loadCollection();
      showToast('Đã chuyển sang chiếc ví này.');
    } catch (error) { showToast(error.message, true); }
  }

  async function initialLoad() {
    try {
      const session = await api('/api/session');
      setCsrf(session.csrf_token);
      if (!session.authenticated) { showAuth('login'); return; }
      enterWorkspace(session.user);
      await refreshDashboard();
    } catch (error) { showAuth('login'); showToast(error.message, true); }
  }

  function installEvents() {
    $$('[data-auth-mode]').forEach((button) => button.addEventListener('click', () => selectAuthMode(button.dataset.authMode)));
    $('#loginForm')?.addEventListener('submit', (event) => submitAuth(event, 'login'));
    $('#registerForm')?.addEventListener('submit', (event) => submitAuth(event, 'register'));
    $$('.nav-button').forEach((button) => button.addEventListener('click', () => setView(button.dataset.view)));
    $$('[data-view]:not(.nav-button)').forEach((button) => button.addEventListener('click', (event) => { event.preventDefault(); setView(button.dataset.view); }));
    $('#walletSelect')?.addEventListener('change', (event) => changeWallet(event.target.value));
    $('#addWalletButton')?.addEventListener('click', () => setDialogOpen($('#walletDialog')));
    $('#closeWalletDialog')?.addEventListener('click', () => setDialogOpen($('#walletDialog'), false));
    $('#newWalletForm')?.addEventListener('submit', createWallet);
    $('#openStakeDialog')?.addEventListener('click', () => setDialogOpen($('#stakeDialog')));
    $('#closeStakeDialog')?.addEventListener('click', () => setDialogOpen($('#stakeDialog'), false));
    $('#openSendDialog')?.addEventListener('click', () => setDialogOpen($('#sendDialog')));
    $('#sendForm')?.addEventListener('submit', sendCoin);
    $('#stakeVcoButton')?.addEventListener('click', () => changeStake('/api/stake', 'Stake'));
    $('#unstakeVcoButton')?.addEventListener('click', () => changeStake('/api/unstake', 'Mở khóa'));
    $('#quickOpenBox')?.addEventListener('click', openBox);
    $('#openBoxButton')?.addEventListener('click', openBox);
    $('#buyBoxButton')?.addEventListener('click', buyBox);
    $('#refreshTrades')?.addEventListener('click', loadTrades);
    $('#shopSearch')?.addEventListener('input', () => renderShopProducts(true));
    $('#shopRarityFilter')?.addEventListener('change', () => renderShopProducts(true));
    const scrollToCatalog = () => $('.catalog-heading')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    $('#shopPrevPage')?.addEventListener('click', () => { shopPage = Math.max(0, shopPage - 1); renderShopProducts(); scrollToCatalog(); });
    $('#shopNextPage')?.addEventListener('click', () => { shopPage += 1; renderShopProducts(); scrollToCatalog(); });
    $('#listItemForm')?.addEventListener('submit', createListing);
    $('#acceptTradeForm')?.addEventListener('submit', acceptTrade);
    $('#closeReveal')?.addEventListener('click', () => setDialogOpen($('#revealDialog'), false));
    $('#revealToCollection')?.addEventListener('click', () => { setDialogOpen($('#revealDialog'), false); setView('collection'); });
    $$('[data-close-dialog]').forEach((button) => button.addEventListener('click', () => setDialogOpen($('#' + button.dataset.closeDialog), false)));
    $('#copyAddressButton')?.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText($('#walletAddress').textContent); showToast('Đã chép địa chỉ ví.'); }
      catch { showToast('Không thể chép địa chỉ trên trình duyệt này.', true); }
    });
    $('#themeButton')?.addEventListener('click', () => {
      document.documentElement.classList.toggle('night-garden');
      localStorage.setItem('mochi-theme', document.documentElement.classList.contains('night-garden') ? 'night' : 'day');
    });
    $('#profileButton')?.addEventListener('click', logout);
    $('#walletList')?.addEventListener('click', (event) => {
      const button = event.target.closest('[data-select-wallet]');
      if (button) changeWallet(button.dataset.selectWallet);
    });
    $('#collectionGrid')?.addEventListener('click', (event) => {
      const button = event.target.closest('[data-list-item]');
      if (button && !button.disabled) listItem(button.dataset.listItem);
    });
    $('#collectionRarityChips')?.addEventListener('click', (event) => {
      const chip = event.target.closest('[data-collection-rarity]');
      if (!chip) return;
      collectionRarity = collectionRarity === chip.dataset.collectionRarity ? '' : chip.dataset.collectionRarity;
      loadCollection();
    });
    $('#offerCollectionGrid')?.addEventListener('click', (event) => {
      const button = event.target.closest('[data-offer-item]');
      if (!button) return;
      offeredInstanceId = button.dataset.offerItem;
      $('#offerInstanceId').value = offeredInstanceId;
      $$('.offer-item-card', $('#offerCollectionGrid')).forEach((card) => card.classList.toggle('is-selected', card === button));
      $('#confirmTradeButton').disabled = false;
    });
    $('#myTradeListings')?.addEventListener('click', (event) => {
      const button = event.target.closest('[data-cancel-listing]');
      if (button) cancelListing(button.dataset.cancelListing);
    });
    $('#tradeListingGrid')?.addEventListener('click', (event) => {
      const button = event.target.closest('[data-accept-listing]');
      if (button) openAcceptTrade(button.dataset.acceptListing);
    });
  }

  if (localStorage.getItem('mochi-theme') === 'night') document.documentElement.classList.add('night-garden');
  installEvents();
  initialLoad();
})();
