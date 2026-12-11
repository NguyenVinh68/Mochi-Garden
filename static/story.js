/*
 * Mochi Garden · lớp kể chuyện.
 * File này chỉ lắng nghe sự kiện mà app.js phát ra (mochi:view, mochi:dashboard, mochi:reveal)
 * và thêm chuyển động. Xóa file này đi, trò chơi vẫn chạy bình thường.
 */
(() => {
  'use strict';

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));
  const calm = window.matchMedia('(prefers-reduced-motion: reduce)');

  /* ---------- 1. Các chương của câu chuyện ---------- */
  const CHAPTERS = {
    overview: { mark: 'I', title: 'Khu vườn của bạn', line: 'Mỗi người làm vườn đều bắt đầu từ một chiếc ví nhỏ và vài đồng VCO.' },
    shop: { mark: 'II', title: 'Chiếc hộp bí mật', line: 'Hai trăm người bạn đang trốn sau những lớp giấy gói. Ai sẽ chọn bạn hôm nay?' },
    collection: { mark: 'IV', title: 'Những người bạn', line: 'Mỗi cuộc gặp được ghi vào sổ, kèm một mã sưu tầm không trùng với ai.' },
    trades: { mark: 'V', title: 'Trao gửi', line: 'Có những người bạn sinh ra để đi tiếp. Trao một, nhận một, không cần đồng coin nào.' },
    guide: { mark: '✎', title: 'Sổ tay người làm vườn', line: 'Những điều nên biết trước khi đi sâu hơn vào khu vườn.' },
  };

  // Hành trình hiển thị ở trang Khu vườn: mỗi bước là một chương.
  const JOURNEY = [
    { icon: '🌱', title: 'Gieo hạt', hint: 'Tạo tài khoản, nhận 5 VCO' },
    { icon: '🎁', title: 'Chiếc hộp đầu tiên', hint: 'Mua một hộp ở cửa hàng' },
    { icon: '✨', title: 'Cuộc gặp gỡ', hint: 'Mở hộp và gặp bạn mới' },
    { icon: '🧺', title: 'Góc sưu tầm', hint: 'Có 5 người bạn trong vườn' },
    { icon: '💌', title: 'Trao gửi', hint: 'Hoàn tất một lần trao đổi' },
  ];

  /**
   * Trả về số bước hành trình người chơi đã hoàn thành (0 → JOURNEY.length).
   * data là kết quả của GET /api/dashboard, gồm:
   *   data.blindboxes        số hộp chưa mở trong ví đang chọn
   *   data.collection_count  số người bạn trong bộ sưu tập (mọi ví)
   *   data.history           tối đa 18 giao dịch gần nhất của ví đang chọn,
   *                          mỗi giao dịch có tx.kind: 'mint' | 'blindbox_purchase' |
   *                          'blindbox_open' | 'collectible_trade' | 'transfer'
   */
  function storyProgress(data) {
    // Ưu tiên số liệu server đếm từ sổ cái trên mọi ví; nếu thiếu thì đọc tạm từ lịch sử gần đây.
    const seen = (kind) => (data.history || []).filter((tx) => tx.kind === kind).length;
    const journey = data.journey || { bought: seen('blindbox_purchase'), opened: seen('blindbox_open'), traded: seen('collectible_trade') };
    const friends = Number(data.collection_count) || 0;
    // Có bạn trong bộ sưu tập nghĩa là chắc chắn đã từng mua và mở hộp (kể cả khi có được nhờ trao đổi).
    const done = [
      true,
      journey.bought > 0 || friends > 0,
      journey.opened > 0 || friends > 0,
      friends >= 5,
      journey.traded > 0,
    ];
    // Truyện đi tuần tự: dừng ở chương đầu tiên chưa xong.
    const firstOpen = done.indexOf(false);
    return firstOpen === -1 ? done.length : firstOpen;
  }

  function chapterBanner(view) {
    const chapter = CHAPTERS[view];
    const panel = $(`[data-panel="${view}"]`);
    if (!chapter || !panel || $('.story-chapter', panel)) return;
    const banner = document.createElement('div');
    banner.className = 'story-chapter';
    banner.innerHTML = `<span class="story-mark">${chapter.mark}</span><div><small>CHƯƠNG ${chapter.mark}</small><b>${chapter.title}</b><p>${chapter.line}</p></div>`;
    panel.prepend(banner);
  }

  function renderJourney(data) {
    const overview = $('[data-panel="overview"]');
    if (!overview) return;
    let journey = $('.story-journey', overview);
    if (!journey) {
      journey = document.createElement('section');
      journey.className = 'story-journey';
      journey.setAttribute('aria-label', 'Hành trình của bạn');
      const anchor = $('.welcome-row', overview);
      anchor ? anchor.after(journey) : overview.prepend(journey);
    }
    const done = Math.max(0, Math.min(JOURNEY.length, Number(storyProgress(data)) || 0));
    const next = JOURNEY[done];
    journey.style.setProperty('--progress', `${(done / JOURNEY.length) * 100}%`);
    journey.innerHTML = `
      <div class="journey-head"><span class="tiny-label">HÀNH TRÌNH CỦA BẠN</span>
        <b>${done === JOURNEY.length ? 'Bạn đã đi hết năm chương. Khu vườn giờ là của bạn ♡' : `Chương tiếp theo: ${next.title}`}</b>
        <small>${done}/${JOURNEY.length} chương</small></div>
      <ol class="journey-track">${JOURNEY.map((step, index) => `
        <li class="journey-step ${index < done ? 'is-done' : index === done ? 'is-current' : ''}">
          <span class="journey-dot">${index < done ? '✓' : step.icon}</span>
          <b>${step.title}</b><small>${step.hint}</small></li>`).join('')}</ol>`;
    // CSP chặn thuộc tính style="" trong HTML, nhưng cho phép đặt qua CSSOM.
    $$('.journey-step', journey).forEach((li, index) => li.style.setProperty('--i', index));
  }

  /* ---------- 2. Hiện dần khi cuộn ---------- */
  const REVEAL_SELECTOR = [
    '.home-grid > *', '.activity-row', '.garden-product-card', '.collection-item', '.trade-card',
    '.my-trade-row', '.guide-steps > article', '.shop-feature', '.catalog-heading', '.collection-banner',
    '.trade-note', '.guide-welcome', '.story-journey', '.activity-panel',
  ].join(',');

  const observer = 'IntersectionObserver' in window
    ? new IntersectionObserver((entries) => entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      entry.target.classList.add('in-view');
      observer.unobserve(entry.target);
    }), { rootMargin: '0px 0px -8% 0px', threshold: 0.08 })
    : null;

  function watchReveals(root = document) {
    const fresh = $$(REVEAL_SELECTOR, root).filter((el) => !el.classList.contains('will-reveal'));
    // Các phần tử cùng một lưới xuất hiện so le, nhưng không chờ quá 0.5 giây.
    fresh.forEach((el, index) => {
      el.classList.add('will-reveal');
      el.style.setProperty('--stagger', `${Math.min(index % 12, 8) * 55}ms`);
      if (!observer || calm.matches) el.classList.add('in-view');
      else observer.observe(el);
    });
  }

  /* ---------- 3. Cánh hoa bay ---------- */
  const PETALS = ['✿', '❀', '✦', '♡', '✧'];
  function petals(host, count, palette) {
    if (calm.matches || !host) return;
    const layer = document.createElement('div');
    layer.className = 'petal-layer';
    layer.setAttribute('aria-hidden', 'true');
    for (let i = 0; i < count; i += 1) {
      const petal = document.createElement('i');
      petal.textContent = PETALS[i % PETALS.length];
      petal.style.setProperty('--x', `${Math.random() * 100}%`);
      petal.style.setProperty('--drift', `${(Math.random() - 0.5) * 160}px`);
      petal.style.setProperty('--spin', `${(Math.random() - 0.5) * 720}deg`);
      petal.style.setProperty('--delay', `${Math.random() * 0.6}s`);
      petal.style.setProperty('--dur', `${2.2 + Math.random() * 1.6}s`);
      petal.style.setProperty('--size', `${12 + Math.random() * 14}px`);
      if (palette) petal.style.color = palette[i % palette.length];
      layer.append(petal);
    }
    host.append(layer);
    setTimeout(() => layer.remove(), 4400);
  }

  function ambientPetals() {
    const art = $('.auth-art');
    if (!art || calm.matches) return;
    const layer = document.createElement('div');
    layer.className = 'petal-layer is-ambient';
    layer.setAttribute('aria-hidden', 'true');
    for (let i = 0; i < 14; i += 1) {
      const petal = document.createElement('i');
      petal.textContent = PETALS[i % 3];
      petal.style.setProperty('--x', `${(i * 7.3) % 100}%`);
      petal.style.setProperty('--drift', `${((i % 5) - 2) * 40}px`);
      petal.style.setProperty('--spin', `${(i % 2 ? 1 : -1) * 360}deg`);
      petal.style.setProperty('--delay', `${-(i * 0.9)}s`);
      petal.style.setProperty('--dur', `${9 + (i % 4) * 2}s`);
      petal.style.setProperty('--size', `${11 + (i % 4) * 4}px`);
      layer.append(petal);
    }
    art.append(layer);
  }

  /* ---------- 4. Mở hộp thành ba cảnh ---------- */
  const RARITY_COLORS = {
    common: ['#9fd8b5', '#f6c7d6', '#fff1b8'],
    uncommon: ['#8fd1c4', '#b9e3a6', '#f6c7d6'],
    rare: ['#9cc7f2', '#c7b8f5', '#f6c7d6'],
    epic: ['#f29cc0', '#c79cf2', '#ffd27a'],
    legendary: ['#ffd25e', '#ffb3c7', '#b8e1ff', '#fff6c9'],
  };
  const CAPTIONS = {
    common: 'Một chồi non vừa nhú lên…',
    uncommon: 'Có tiếng lá xào xạc bên trong…',
    rare: 'Một nụ hoa đang hé mở…',
    epic: 'Cả khu vườn như bừng sáng!',
    legendary: 'Một vì sao rơi xuống khu vườn!',
  };
  let timers = [];
  let currentRarity = 'common';

  function clearTimers() { timers.forEach(clearTimeout); timers = []; }

  function finishReveal(dialog) {
    clearTimers();
    dialog.classList.remove('is-unboxing', 'stage-shake', 'stage-burst');
    dialog.classList.add('is-revealed');
    const count = { common: 14, uncommon: 18, rare: 22, epic: 30, legendary: 44 }[currentRarity] || 16;
    petals(dialog, count, RARITY_COLORS[currentRarity]);
  }

  function playReveal(product) {
    const dialog = $('#revealDialog');
    if (!dialog) return;
    currentRarity = product?.rarity || 'common';
    clearTimers();
    dialog.dataset.rarity = currentRarity;
    dialog.classList.remove('is-revealed');
    if (calm.matches) { dialog.classList.add('is-revealed'); return; }
    const caption = $('.unbox-caption', dialog);
    if (caption) caption.textContent = 'Chiếc hộp đang rung rinh…';
    dialog.classList.add('is-unboxing', 'stage-shake');
    timers.push(setTimeout(() => {
      dialog.classList.replace('stage-shake', 'stage-burst');
      if (caption) caption.textContent = CAPTIONS[currentRarity] || CAPTIONS.common;
    }, 1100));
    timers.push(setTimeout(() => finishReveal(dialog), 1900));
  }

  /* ---------- 5. Chiều sâu khi rê chuột ---------- */
  function parallax(selector) {
    const host = $(selector);
    if (!host || calm.matches || window.matchMedia('(pointer: coarse)').matches) return;
    host.addEventListener('pointermove', (event) => {
      const box = host.getBoundingClientRect();
      host.style.setProperty('--px', ((event.clientX - box.left) / box.width - 0.5).toFixed(3));
      host.style.setProperty('--py', ((event.clientY - box.top) / box.height - 0.5).toFixed(3));
    });
    host.addEventListener('pointerleave', () => { host.style.setProperty('--px', 0); host.style.setProperty('--py', 0); });
  }

  /* ---------- 6. Số liệu "nảy" khi thay đổi ---------- */
  function bumpOnChange(selector) {
    const el = $(selector);
    if (!el) return;
    let last = el.textContent;
    new MutationObserver(() => {
      if (el.textContent === last) return;
      last = el.textContent;
      el.classList.remove('is-bumped');
      void el.offsetWidth; // khởi động lại animation
      el.classList.add('is-bumped');
    }).observe(el, { childList: true, characterData: true, subtree: true });
  }

  /* ---------- Gắn mọi thứ lại ---------- */
  document.addEventListener('mochi:view', (event) => {
    const view = event.detail;
    chapterBanner(view);
    const panel = $(`[data-panel="${view}"]`);
    if (panel && !calm.matches) {
      panel.classList.remove('is-entering');
      void panel.offsetWidth;
      panel.classList.add('is-entering');
    }
    watchReveals(panel || document);
  });

  document.addEventListener('mochi:dashboard', (event) => {
    renderJourney(event.detail);
    watchReveals($('[data-panel="overview"]') || document);
  });

  document.addEventListener('mochi:reveal', (event) => playReveal(event.detail));

  function init() {
    const dialog = $('#revealDialog');
    dialog?.addEventListener('click', (event) => {
      if (dialog.classList.contains('is-unboxing') && event.target.closest('.unbox-scene')) finishReveal(dialog);
    });
    // Sự kiện 'close' được trình duyệt gửi sau một nhịp: nếu hộp thoại đã mở lại cho hộp mới thì bỏ qua.
    dialog?.addEventListener('close', () => {
      if (dialog.open) return;
      clearTimers();
      dialog.classList.remove('is-unboxing', 'stage-shake', 'stage-burst', 'is-revealed');
    });

    // Lưới sản phẩm, bộ sưu tập và trao đổi được app.js vẽ lại bằng innerHTML: theo dõi để hiện dần phần tử mới.
    const main = $('.garden-main');
    if (main) new MutationObserver(() => watchReveals(main)).observe(main, { childList: true, subtree: true });

    ambientPetals();
    parallax('.hero-garden-card');
    parallax('.auth-art');
    parallax('.shop-feature');
    ['#headerBalance', '#walletBalance', '#overviewBoxCount', '#shopBoxCount'].forEach(bumpOnChange);
    // Phòng khi app.js đã đổi trang trước lúc file này chạy.
    const visible = $('.view-panel.is-visible');
    if (visible) chapterBanner(visible.dataset.panel);
    watchReveals();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
