const DEMO = false; // Django API tayyor boʻlgach: false
const DEBUG = false; // Development rejimida true, production'da false
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);

/* Mavzu */
const setTheme = t => {
  document.documentElement.dataset.theme = t;
  $('theme').textContent = t === 'dark' ? '☀️ Yorugʻ' : '🌙 Tungi';
  try { localStorage.setItem('theme', t) } catch {}
};
let saved; try { saved = localStorage.getItem('theme') } catch {}
setTheme(saved || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'));
$('theme').onclick = () => setTheme(document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark');

/* API */
const csrf = () => (document.cookie.match(/csrftoken=([^;]+)/) || [])[1] || '';
async function call(url, options = {}) {
  const r = await fetch(url, {...options, headers: {'X-CSRFToken': csrf(), ...options.headers}});
  if (!r.ok) throw new Error(r.status);
  return r.status === 204 ? null : r.json();
}
let demo = [
  {id: 1, name: 'Mehnat qoʻllanmasi.pdf', pages: 84, status: 'ready'},
  {id: 2, name: 'Buxgalteriya asoslari.pdf', pages: 47, status: 'pending'}
];
const api = DEMO ? {
  list: async () => demo,
  upload: async f => {
    const d = {id: Date.now(), name: f.name, status: 'pending'};
    demo.push(d);
    // Demo rejimda ham statusni o'zgartirmaymiz - real holatni ko'rsatish uchun
  },
  remove: async id => demo = demo.filter(d => d.id !== id),
  search: async () => demo.some(d => d.status === 'ready')
    ? Array.from({length: 10}, (_, i) => ({
        file: demo.find(d => d.status === 'ready').name, page: 12 + i * 3, score: 94 - i * 4,
        text: 'Namunaviy parcha: xodimning maoshi ishlangan vaqt va belgilangan tarif stavkasi asosida hisoblab chiqiladi.'
      })) : []
} : {
  list: () => call('/api/documents/'),
  upload: f => { const body = new FormData(); body.append('file', f); return call('/api/documents/', {method: 'POST', body}) },
  remove: id => call(`/api/documents/${id}/`, {method: 'DELETE'}),
  search: query => call('/api/search/', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({query})})
};

/* Hujjatlar */
const labels = {ready: '✓ Qidiruvga tayyor', pending: '⏳ Kutilmoqda: AI ga o\'qitilishi kerak', training: '🔄 O\'qitilmoqda', error: '✕ Xatolik: faylni o\'qib bo\'lmadi'};
let timer;

// Modal functionality
const modal = {
  el: null,
  callback: null,
  
  init() {
    this.el = $('modal');
    $('modalCancel').onclick = () => this.hide();
    $('modalBackdrop').onclick = () => this.hide();
    $('modalConfirm').onclick = () => {
      if (this.callback) this.callback();
      this.hide();
    };
    // ESC tugmasi bilan yopish
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && this.el.style.display === 'flex') {
        this.hide();
      }
    });
  },
  
  show(text, confirmCallback) {
    $('modalText').textContent = text;
    this.callback = confirmCallback;
    this.el.style.display = 'flex';
    document.body.style.overflow = 'hidden';
    $('modalConfirm').focus();
  },
  
  hide() {
    this.el.style.display = 'none';
    document.body.style.overflow = '';
    this.callback = null;
  }
};

async function refresh() {
  clearTimeout(timer);
  try {
    const docs = await api.list();
    $('docs').innerHTML = docs.map(d => `<li class="doc"><div>${esc(d.name)}
      <small>${d.pages ? esc(d.pages) + ' sahifa' : ''}</small>
      <small class="${esc(d.status)}">${labels[d.status] || labels.pending}</small></div>
      <button type="button" data-id="${esc(d.id)}" data-name="${esc(d.name)}" aria-label="${esc(d.name)} faylini oʻchirish">Oʻchirish</button></li>`).join('')
      || '<li class="note">Hali hujjat yoʻq. Birinchi PDF faylni yuklang.</li>';
    
    // Faqat pending yoki training holatdagi hujjatlar bo'lsa, polling davom ettirish
    const hasProcessing = docs.some(d => ['pending', 'training'].includes(d.status));
    if (hasProcessing) {
      timer = setTimeout(refresh, 3000);
      if (DEBUG) console.log('Polling: Pending/training hujjatlar mavjud, 3 soniyadan keyin yangilanadi');
    } else {
      if (DEBUG) console.log('Polling to\'xtatildi: Barcha hujjatlar tayyor yoki xatolik holatida');
    }
  } catch { 
    $('docNote').textContent = 'Roʻyxatni olib boʻlmadi. Sahifani yangilang.';
  }
}
async function upload(files) {
  $('docNote').textContent = '';
  for (const f of files) {
    if (!f.name.toLowerCase().endsWith('.pdf')) { $('docNote').textContent = `${f.name}: faqat PDF yuklash mumkin.`; continue }
    try { await api.upload(f) } catch { $('docNote').textContent = `${f.name} yuklanmadi. Qayta urinib koʻring.` }
    refresh();
  }
}
$('files').onchange = e => { upload([...e.target.files]); e.target.value = '' };
const drop = $('drop');
drop.ondragover = e => { e.preventDefault(); drop.classList.add('over') };
drop.ondragleave = () => drop.classList.remove('over');
drop.ondrop = e => { e.preventDefault(); drop.classList.remove('over'); upload([...e.dataTransfer.files]) };
$('docs').onclick = async e => {
  const id = e.target.dataset.id;
  const name = e.target.dataset.name;
  if (!id) return;
  
  // Show confirmation modal with properly formatted message
  const displayName = name.length > 60 ? name.substring(0, 57) + '...' : name;
  modal.show(
    `"${displayName}" hujjatini oʻchirishni tasdiqlaysizmi?`,
    async () => {
      try {
        await api.remove(Number(id));
        $('results').innerHTML = '';
        $('status').textContent = 'Hujjat oʻchirildi.';
        refresh();
      } catch {
        $('docNote').textContent = 'Oʻchirib boʻlmadi. Qayta urinib koʻring.';
      }
    }
  );
};

/* Qidiruv */
function highlight(text, query) {
  const words = query.split(/\s+/).filter(w => w.length > 2).map(w => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
  if (!words.length) return esc(text);
  return text.split(new RegExp(`(${words.join('|')})`, 'gi'))
    .map((part, i) => i % 2 ? `<mark>${esc(part)}</mark>` : esc(part)).join('');
}
let latest = 0;
$('form').onsubmit = async e => {
  e.preventDefault();
  const query = $('q').value.trim(), run = ++latest;
  if (!query) return;
  $('status').textContent = 'Qidirilmoqda…';
  $('results').innerHTML = '';
  try {
    const rows = (await api.search(query)).sort((a, b) => b.score - a.score).slice(0, 10);
    if (run !== latest) return;
    $('status').textContent = rows.length ? `${rows.length} ta natija${DEMO ? ' (namoyish maʼlumotlari)' : ''}` : 'Natija yoʻq. Tayyor hujjat borligini tekshiring.';
    $('results').innerHTML = rows.map(r => `<li class="result">
      <div class="meta"><span class="file">${esc(r.file)}</span><span class="page">${esc(r.page)}-sahifa</span>
      <span class="score">${Math.round(r.score)}% oʻxshash</span></div>
      <div class="bar" aria-hidden="true"><i style="width:${Number(r.score)}%"></i></div>
      <p class="text">${highlight(r.text, query)}</p></li>`).join('');
  } catch { if (run === latest) $('status').textContent = 'Qidiruv bajarilmadi. Qayta urinib koʻring.' }
};

// Initialize modal
modal.init();
refresh();