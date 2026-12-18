(function () {
  'use strict';

  const TOUR = window.TOUR;
  const app = document.getElementById('app');
  const backBtn = document.querySelector('.topbar__back');
  const progressEl = document.querySelector('.topbar__progress');
  const langBtn = document.querySelector('.topbar__lang');

  // ---------- 다국어 문구 ----------
  const I18N = {
    ko: {
      docTitle: '대영박물관 성경 유물 Self Guided Tour',
      eyebrow: '',
      heroTitle: '대영박물관에서 만나는<br>성경 속 유물',
      heroSub: (n, h, m) => `Self Guided Tour · 7개 시대 · 유물 ${n}점 · 약 ${h}시간 ${m}분`,
      search: '유물 이름, 방 번호로 찾기 (예: 라기스, Room 10)',
      tourOrder: '투어 순서',
      tourIntro: '이스라엘에서 로마까지, 유물을 통해 성경 시대의 역사와 문화를 살펴봅니다. 유물은 성경의 사건을 직접 증명하기보다 본문의 배경을 이해하도록 돕습니다. 성경이 증언하는 하나님의 언약과 섭리, 그리스도 안에서 이루신 구원의 역사를 함께 묵상해 보세요.',
      roomMeta: (min, n) => `${min}분 · 유물 ${n}개`,
      roomMetaDone: (min, n, d) => `${min}분 · 유물 ${n}개 · ${d}개 관람`,
      route: '🗺️ 추천 관람 동선',
      routeShort: '추천 관람 동선',
      routeGo: '동선 한눈에 보기 →',
      toList: '유물 목록으로 →',
      home: '처음으로',
      nextRoom: '다음 전시실',
      finished: '관람을 마쳤습니다 · 처음으로 →',
      backToList: '← 유물 목록으로 돌아가기',
      markDone: '이 유물 관람 완료',
      done: '✓ 관람 완료',
      progressTitle: '관람 완료한 유물',
      results: (n) => `${n}개 결과`,
      noResults: '검색 결과가 없습니다.',
      notFound: '페이지를 찾을 수 없습니다.',
      back: '뒤로',
      imp: { 'Most Important': '꼭 보세요', 'Very Important': '매우 중요', Important: '중요' },
      locLine: /^\s*방\s*:/,
    },
    en: {
      docTitle: 'British Museum Bible Artefacts · Self Guided Tour',
      eyebrow: '',
      heroTitle: 'Bible Artefacts at<br>the British Museum',
      heroSub: (n, h, m) => `Self Guided Tour · 7 eras · ${n} artefacts · approx. ${h} hr ${m} min`,
      search: 'Search by artefact or room (e.g. Lachish, Room 10)',
      tourOrder: 'Tour route',
      tourIntro: 'Explore the history and cultures of the biblical world, from Israel to Rome. Artefacts help us understand the setting of Scripture; they do not by themselves prove its events. As you walk, reflect on Scripture’s witness to God’s covenant faithfulness, providence, and the salvation accomplished in Christ.',
      roomMeta: (min, n) => `${min} min · ${n} artefacts`,
      roomMetaDone: (min, n, d) => `${min} min · ${n} artefacts · ${d} seen`,
      route: '🗺️ Suggested route',
      routeShort: 'Suggested route',
      routeGo: 'View the route →',
      toList: 'Back to artefacts →',
      home: 'Back to start',
      nextRoom: 'Next room',
      finished: 'Tour complete! Back to start →',
      backToList: '← Back to artefact list',
      markDone: 'Mark as seen',
      done: '✓ Seen',
      progressTitle: 'Artefacts seen',
      results: (n) => `${n} result${n === 1 ? '' : 's'}`,
      noResults: 'No results found.',
      notFound: 'Page not found',
      back: 'Back',
      imp: { 'Most Important': 'Must see', 'Very Important': 'Highly recommended', Important: 'Recommended' },
      locLine: /^\s*Room\s*:/i,
    },
  };
  const IMP_CLS = { 'Most Important': 'imp--most', 'Very Important': 'imp--very', Important: 'imp--imp' };
  const LANGS = Object.keys(TOUR.langs);

  // ---------- 상태 ----------
  const LANG_KEY = 'bm-bible-tour:lang';
  const STORE_KEY = 'bm-bible-tour:visited';
  const defaultLang = () => {
    const saved = localStorage.getItem(LANG_KEY);
    if (LANGS.includes(saved)) return saved;
    return /^ko\b/i.test(navigator.language || '') ? 'ko' : 'en';
  };
  let lang = defaultLang();
  let T = I18N[lang];
  let rooms = TOUR.langs[lang].rooms;

  // 관람 기록: 언어가 달라도 같은 유물이면 함께 체크
  const visited = new Set(JSON.parse(localStorage.getItem(STORE_KEY) || '[]'));
  const saveVisited = () => localStorage.setItem(STORE_KEY, JSON.stringify([...visited]));
  const isDone = (a) => visited.has(a.id) || (a.match && visited.has(a.match));
  const allArtefacts = () => rooms.flatMap((r) => r.artefacts.map((a) => ({ room: r, a })));

  function updateProgress() {
    const all = allArtefacts();
    progressEl.textContent = `${all.filter(({ a }) => isDone(a)).length} / ${all.length}`;
    progressEl.title = T.progressTitle;
  }

  // ---------- helpers ----------
  const esc = (s) =>
    String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const href = (...p) => `#/${[lang, ...p].join('/')}`;

  const firstImage = (blocks) => {
    for (const b of blocks || []) {
      if (b.type === 'image') return b.src;
      const inner = firstImage(b.children);
      if (inner) return inner;
    }
    return null;
  };

  function locChips(loc) {
    const parts = [];
    if (loc.room) parts.push(`<span class="chip chip--room">Room ${esc(loc.room)}</span>`);
    if (loc.case) parts.push(`<span class="chip">Case ${esc(loc.case)}</span>`);
    if (loc.number) parts.push(`<span class="chip chip--mono">${esc(loc.number)}</span>`);
    return parts.join('');
  }
  const impBadge = (imp) => (IMP_CLS[imp] ? `<span class="imp ${IMP_CLS[imp]}">${T.imp[imp]}</span>` : '');

  // ---------- Notion 블록 렌더링 ----------
  function colorClass(c) {
    if (!c) return '';
    return c.endsWith('_background') ? `bg-${c.replace('_background', '')}` : `fg-${c}`;
  }

  function rich(spans) {
    return (spans || [])
      .map((s) => {
        let h = esc(s.t).replace(/\n/g, '<br>');
        if (s.c) h = `<code>${h}</code>`;
        if (s.b) h = `<strong>${h}</strong>`;
        if (s.i) h = `<em>${h}</em>`;
        if (s.u) h = `<u>${h}</u>`;
        if (s.s) h = `<s>${h}</s>`;
        if (s.h) h = `<span class="${colorClass(s.h)}">${h}</span>`;
        if (s.a) h = `<a href="${esc(s.a)}" target="_blank" rel="noopener">${h}</a>`;
        return h;
      })
      .join('');
  }

  const isBlank = (spans) => !(spans || []).some((s) => s.t.trim());

  function renderBlocks(blocks) {
    let html = '';
    let list = null;
    const flush = () => {
      if (list) html += `<ol class="n-ol">${list}</ol>`;
      list = null;
    };
    for (const b of blocks || []) {
      if (b.type === 'numbered_list') {
        list = (list || '') + `<li>${rich(b.text)}${renderBlocks(b.children)}</li>`;
        continue;
      }
      flush();
      html += renderBlock(b);
    }
    flush();
    return html;
  }

  function renderBlock(b) {
    const kids = renderBlocks(b.children);
    const cc = colorClass(b.color);
    switch (b.type) {
      case 'text':
        return isBlank(b.text) && !kids ? '' : `<p class="n-p ${cc}">${rich(b.text)}</p>${kids}`;
      case 'spacer':
        return '<div class="n-spacer"></div>';
      case 'sub_header':
      case 'header':
        return isBlank(b.text) ? '' : `<h2 class="n-h2 ${cc}">${rich(b.text)}</h2>${kids}`;
      case 'sub_sub_header':
        return isBlank(b.text) ? '' : `<h3 class="n-h3 ${cc}">${rich(b.text)}</h3>${kids}`;
      case 'quote':
        return `<blockquote class="n-quote ${cc}">${rich(b.text)}${kids}</blockquote>`;
      case 'callout': {
        const icon = b.icon && !b.icon.startsWith('/') && !b.icon.startsWith('http') ? `<span class="n-callout__icon">${esc(b.icon)}</span>` : '';
        const reflectionClass = b.reflection_prompt ? ' n-callout--reflection' : '';
        return `<aside class="n-callout ${cc || 'bg-gray'}${reflectionClass}">${icon}<div>${
          isBlank(b.text) ? '' : `<p class="n-p">${rich(b.text)}</p>`
        }${kids}</div></aside>`;
      }
      case 'image':
        return `<figure class="n-img"><img src="${esc(b.src)}" alt="${esc(b.caption || '')}" loading="lazy" data-zoom>${
          b.caption ? `<figcaption>${esc(b.caption)}</figcaption>` : ''
        }</figure>`;
      case 'table':
        return `<div class="n-table-wrap"><table class="n-table">${b.rows
          .map((r, i) => `<tr>${r.map((c) => (i === 0 ? `<th>${rich(c)}</th>` : `<td>${rich(c)}</td>`)).join('')}</tr>`)
          .join('')}</table></div>`;
      case 'column_list':
        return `<div class="n-cols">${kids}</div>`;
      case 'column':
        return `<div class="n-col">${kids}</div>`;
      case 'divider':
        return '<hr class="n-hr">';
      default:
        return kids;
    }
  }

  // 상세페이지에서 이미 위에 보여준 대표 이미지 / 위치 문구는 본문에서 제외
  function bodyBlocks(blocks, hero) {
    let heroRemoved = false;
    return blocks.filter((b, i) => {
      if (!heroRemoved && b.type === 'image' && b.src === hero) {
        heroRemoved = true;
        return false;
      }
      if (i < 5 && b.type === 'text' && T.locLine.test((b.text || []).map((s) => s.t).join(''))) return false;
      return true;
    });
  }

  // ---------- Views ----------
  function viewHome() {
    const all = allArtefacts();
    const totalMin = rooms.reduce((s, r) => s + (r.minutes || 0), 0);
    const cards = rooms
      .map((r, i) => {
        const done = r.artefacts.filter(isDone).length;
        const pct = Math.round((done / r.artefacts.length) * 100);
        return `
        <a class="room-card" href="${href('room', r.id)}">
          <div class="room-card__img"><img src="${esc(r.cover)}" alt="" loading="lazy"></div>
          <div class="room-card__body">
            <span class="room-card__no">${String(i + 1).padStart(2, '0')}</span>
            <h3>${esc(r.name)}</h3>
            <p class="muted">${T.roomMeta(r.minutes, r.artefacts.length)}</p>
            <div class="bar"><span style="width:${pct}%"></span></div>
          </div>
        </a>`;
      })
      .join('');

    return `
      ${TOUR.cover ? `<div class="brand"><img src="${esc(TOUR.cover)}" alt="Hanbeet Church"></div>` : ''}
      <section class="hero">
        <div class="hero__inner">
          ${T.eyebrow ? `<p class="eyebrow">${T.eyebrow}</p>` : ''}
          <h1>${T.heroTitle}</h1>
          <p class="hero__sub">${T.heroSub(all.length, Math.floor(totalMin / 60), totalMin % 60)}</p>
        </div>
      </section>

      <section class="wrap">
        <div class="search">
          <input id="q" type="search" placeholder="${esc(T.search)}" autocomplete="off">
        </div>
        <div id="results"></div>

        <div id="rooms">
          <h2 class="section-title">${T.tourOrder}</h2>
          <p class="muted">${T.tourIntro}</p>
          <div class="room-grid">${cards}</div>
        </div>
      </section>`;
  }

  function artefactRow(room, a) {
    const img = firstImage(a.blocks);
    const done = isDone(a);
    return `
      <a class="art-row ${done ? 'is-done' : ''}" href="${href('room', room.id, a.id)}">
        <div class="art-row__img">${img ? `<img src="${esc(img)}" alt="" loading="lazy">` : ''}</div>
        <div class="art-row__body">
          <h3>${esc(a.title)}</h3>
          ${a.sub ? `<p class="en">${esc(a.sub)}</p>` : ''}
          <div class="chips">${impBadge(a.importance)}${locChips(a.loc)}</div>
        </div>
        <span class="art-row__check" aria-label="${done ? esc(T.done) : ''}">${done ? '✓' : ''}</span>
      </a>`;
  }

  function viewRoom(room) {
    const idx = rooms.indexOf(room);
    const next = rooms[idx + 1];
    const prev = rooms[idx - 1];
    const done = room.artefacts.filter(isDone).length;
    return `
      <section class="room-hero" style="--cover:url('${esc(room.cover)}')">
        <div class="room-hero__inner">
          <p class="eyebrow">${String(idx + 1).padStart(2, '0')} / ${String(rooms.length).padStart(2, '0')}</p>
          <h1>${esc(room.name)}</h1>
          <p>${T.roomMetaDone(room.minutes, room.artefacts.length, done)}</p>
        </div>
      </section>
      <section class="wrap">
        ${
          room.route
            ? `<a class="route-card" href="${href('room', room.id, 'route')}">
                <span class="route-card__label">${T.route}</span>
                <span class="route-card__path">${esc(room.route.title)}</span>
                <span class="route-card__go">${T.routeGo}</span>
              </a>`
            : ''
        }
        <div class="art-list">${room.artefacts.map((a) => artefactRow(room, a)).join('')}</div>
        <nav class="pager">
          ${prev ? `<a href="${href('room', prev.id)}">← ${esc(prev.name)}</a>` : '<span></span>'}
          ${next ? `<a href="${href('room', next.id)}">${esc(next.name)} →</a>` : `<a href="${href()}">${T.home}</a>`}
        </nav>
      </section>`;
  }

  function viewRoute(room) {
    return `
      <article class="wrap article">
        <p class="eyebrow">${esc(room.name)} · ${T.routeShort}</p>
        <h1 class="article__title">${esc(room.route.title).replace(/ → /g, ' <span class="arrow">→</span> ')}</h1>
        <div class="n-body">${renderBlocks(room.route.blocks)}</div>
        <a class="btn" href="${href('room', room.id)}">${T.toList}</a>
      </article>`;
  }

  function viewArtefact(room, a) {
    const hero = firstImage(a.blocks);
    const i = room.artefacts.indexOf(a);
    const prev = room.artefacts[i - 1];
    const next = room.artefacts[i + 1];
    const nextRoom = rooms[rooms.indexOf(room) + 1];
    const done = isDone(a);
    return `
      <article class="article">
        ${hero ? `<div class="art-hero"><img src="${esc(hero)}" alt="${esc(a.title)}" data-zoom></div>` : ''}
        <div class="wrap">
          <a class="article__list-back" href="${href('room', room.id)}">${T.backToList}</a>
          <p class="eyebrow"><a href="${href('room', room.id)}">${esc(room.name)}</a> · ${i + 1} / ${room.artefacts.length}</p>
          <h1 class="article__title">${esc(a.title)}</h1>
          ${a.sub ? `<p class="en en--lg">${esc(a.sub)}</p>` : ''}
          <div class="chips">${impBadge(a.importance)}${locChips(a.loc)}</div>
          <div class="n-body">${renderBlocks(bodyBlocks(a.blocks, hero))}</div>
          <div class="article__actions">
            <a class="article__list-back article__list-back--bottom" href="${href('room', room.id)}">${T.backToList}</a>
            <button class="btn btn--check ${done ? 'is-done' : ''}" data-toggle="${a.id}">${done ? T.done : T.markDone}</button>
          </div>
          <nav class="pager">
            ${prev ? `<a href="${href('room', room.id, prev.id)}">← ${esc(prev.title)}</a>` : '<span></span>'}
            ${
              next
                ? `<a href="${href('room', room.id, next.id)}">${esc(next.title)} →</a>`
                : nextRoom
                ? `<a href="${href('room', nextRoom.id)}">${T.nextRoom}: ${esc(nextRoom.name)} →</a>`
                : `<a href="${href()}">${T.finished}</a>`
            }
          </nav>
        </div>
      </article>`;
  }

  const viewNotFound = () => `<section class="wrap"><h1>${T.notFound}</h1><a class="btn" href="${href()}">${T.home}</a></section>`;

  // ---------- 검색 ----------
  function bindSearch() {
    const q = document.getElementById('q');
    if (!q) return;
    const results = document.getElementById('results');
    const roomsEl = document.getElementById('rooms');
    q.addEventListener('input', () => {
      const v = q.value.trim().toLowerCase();
      if (!v) {
        results.innerHTML = '';
        roomsEl.hidden = false;
        return;
      }
      const roomNo = v.match(/^(?:room\s*)?(\d+[ab]?)$/);
      const hits = allArtefacts().filter(({ room, a }) =>
        roomNo
          ? a.loc.room === roomNo[1]
          : [a.title, a.sub, room.name, a.loc.number].join(' ').toLowerCase().includes(v)
      );
      roomsEl.hidden = true;
      results.innerHTML = hits.length
        ? `<p class="muted">${T.results(hits.length)}</p><div class="art-list">${hits.map(({ room, a }) => artefactRow(room, a)).join('')}</div>`
        : `<p class="muted">${T.noResults}</p>`;
    });
  }

  // ---------- 언어 전환: 지금 보고 있는 페이지를 다른 언어로 ----------
  function equivalentHash(target, parts) {
    const [section, roomId, sub] = parts;
    if (section !== 'room' || !roomId) return `#/${target}`;
    const targetRoom = TOUR.langs[target].rooms.find((r) => r.id === roomId);
    if (!targetRoom) return `#/${target}`;
    if (!sub) return `#/${target}/room/${roomId}`;
    if (sub === 'route') return `#/${target}/room/${roomId}${targetRoom.route ? '/route' : ''}`;
    const a = rooms.find((r) => r.id === roomId)?.artefacts.find((x) => x.id === sub);
    const match = a?.match && targetRoom.artefacts.find((x) => x.id === a.match);
    return `#/${target}/room/${roomId}${match ? '/' + match.id : ''}`;
  }

  // ---------- 이벤트 ----------
  document.addEventListener('click', (e) => {
    const img = e.target.closest('img[data-zoom]');
    if (img) {
      const lb = document.createElement('div');
      lb.className = 'lightbox';
      lb.innerHTML = `<img src="${img.getAttribute('src')}" alt="">`;
      lb.addEventListener('click', () => lb.remove());
      document.body.appendChild(lb);
      return;
    }
    const tog = e.target.closest('[data-toggle]');
    if (tog) {
      const a = allArtefacts().find(({ a }) => a.id === tog.dataset.toggle)?.a;
      if (!a) return;
      const ids = [a.id, a.match].filter(Boolean);
      const done = !isDone(a);
      ids.forEach((id) => (done ? visited.add(id) : visited.delete(id)));
      saveVisited();
      updateProgress();
      tog.classList.toggle('is-done', done);
      tog.textContent = done ? T.done : T.markDone;
    }
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') document.querySelector('.lightbox')?.remove();
  });

  // ---------- Router: #/{lang}/room/{roomId}/{artefactId|route} ----------
  function route() {
    const parts = location.hash.replace(/^#\/?/, '').split('/').filter(Boolean);
    if (!LANGS.includes(parts[0])) {
      // 예전 주소(#/room/...)나 빈 주소는 저장된 언어로
      location.replace(`#/${[lang, ...parts].join('/')}`);
      return;
    }
    lang = parts.shift();
    localStorage.setItem(LANG_KEY, lang);
    T = I18N[lang];
    rooms = TOUR.langs[lang].rooms;
    document.documentElement.lang = lang;

    const other = LANGS.find((l) => l !== lang);
    langBtn.textContent = other === 'ko' ? '한국어' : 'English';
    langBtn.href = equivalentHash(other, parts);
    langBtn.lang = other;

    let html;
    let back = null;
    let title = T.docTitle;
    if (!parts.length) {
      html = viewHome();
    } else if (parts[0] === 'room') {
      const room = rooms.find((r) => r.id === parts[1]);
      if (!room) html = viewNotFound();
      else if (!parts[2]) {
        html = viewRoom(room);
        back = href();
        title = `${room.name} · ${title}`;
      } else if (parts[2] === 'route' && room.route) {
        html = viewRoute(room);
        back = href('room', room.id);
        title = `${room.name} ${T.routeShort} · ${title}`;
      } else {
        const a = room.artefacts.find((x) => x.id === parts[2]);
        html = a ? viewArtefact(room, a) : viewNotFound();
        back = href('room', room.id);
        if (a) title = `${a.title} · ${title}`;
      }
    } else html = viewNotFound();

    app.innerHTML = html;
    document.title = title;
    backBtn.hidden = !back;
    backBtn.setAttribute('aria-label', T.back);
    if (back) backBtn.href = back;
    document.querySelector('.topbar__title').href = href();
    window.scrollTo(0, 0);
    bindSearch();
    updateProgress();
  }

  window.addEventListener('hashchange', route);
  route();
})();
