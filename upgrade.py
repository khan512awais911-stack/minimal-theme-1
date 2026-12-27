"""Upgrade the expected WO Chat HTML into index-vip.html.

Usage: python upgrade.py index.html
"""
import re
import sys

VIP_JS = r'''<script>
(() => {
  const view = document.getElementById('view');
  const THEMES = {Blue:'', Gold:'#9a7209', Purple:'#7c35cf', Rose:'#c92c62', Emerald:'#0b7f54', Sunset:'#c2510f'};
  const WALLS = {None:'', Aurora:'radial-gradient(circle at 20% 15%,#0b4a5c,transparent 55%),radial-gradient(circle at 85% 80%,#3b1d63,transparent 55%)', Royal:'linear-gradient(160deg,#2a1f04,#000 45%,#1c1503)', Ocean:'linear-gradient(180deg,#04223a,#000)'};
  const get = (k, d) => { try { return JSON.parse(localStorage.getItem('vx-' + k)) ?? d; } catch { return d; } };
  const set = (k, v) => localStorage.setItem('vx-' + k, JSON.stringify(v));
  const note = t => { document.getElementById('note').textContent = t; };
  const mk = (tag, cls = '', text = '', onclick) => {
    const e = document.createElement(tag);
    e.className = cls; e.textContent = text;
    if (tag === 'button') e.type = 'button';
    if (onclick) e.onclick = onclick;
    return e;
  };

  const css = mk('style');
  css.textContent = `.vip .msg.mine,.vip .gold,.vip .composer .icon:last-child{background:var(--vip)!important}
.emoji{display:grid;grid-template-columns:repeat(8,1fr);max-height:32dvh;overflow-y:auto;border-radius:22px}.emoji button{padding:6px 0}
.msg.big{font-size:40px;line-height:1.25}.msg{font-size:var(--vx-size,17px)}
.vx-wall #view .grow:has(.msg){background:var(--vx-wall);border-radius:24px}
.vx-private .msg:not(:hover):not(:active),.vx-private .chat small{filter:blur(6px)}
.msg.vx-star{outline:1.5px solid #ffd60a}.msg.vx-hide{display:none}
.vx-bar{display:flex;gap:6px;flex:none;overflow-x:auto;scrollbar-width:none}
.vx-bar>*{flex:none;padding:8px 14px;font-size:14px}.vx-bar>input{flex:1 0 140px;min-height:38px;border-radius:999px}
.vx-bar>[aria-pressed=true]{background:#ffd60a;color:#000}
.vx-down{position:fixed;right:20px;bottom:150px;z-index:4;width:44px;height:44px;padding:0;border-radius:50%;background:#2c2c2e}
.vx-lock{position:fixed;inset:0;z-index:10000;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;padding:24px;background:#000}
.vx-lock input{width:220px;text-align:center;font-size:24px;letter-spacing:.3em}`;
  document.head.append(css);

  function applyLook() {
    const root = document.documentElement, color = THEMES[localStorage.getItem('wc-vip')] || '';
    const wall = WALLS[get('wall', 'None')] || '';
    root.classList.toggle('vip', !!color);
    root.classList.toggle('vx-wall', !!wall);
    root.classList.toggle('vx-private', get('private', false));
    root.style.setProperty('--vip', color);
    root.style.setProperty('--vx-wall', wall);
    root.style.setProperty('--vx-size', get('size', 17) + 'px');
  }

  /* App lock: a screen lock for this device, separate from message encryption */
  const hash = async (pin, salt) => {
    const key = await crypto.subtle.importKey('raw', new TextEncoder().encode(pin), 'PBKDF2', false, ['deriveBits']);
    const bits = await crypto.subtle.deriveBits({name:'PBKDF2', hash:'SHA-256', salt:new TextEncoder().encode(salt), iterations:200000}, key, 256);
    return btoa(String.fromCharCode(...new Uint8Array(bits)));
  };
  function lock() {
    const saved = get('pin', null);
    if (!saved || document.querySelector('.vx-lock')) return;
    const box = mk('div', 'vx-lock'), pin = mk('input'), msg = mk('p');
    const main = document.querySelector('main');
    pin.type = 'password'; pin.inputMode = 'numeric'; pin.maxLength = 8; pin.placeholder = 'PIN';
    const hidden = [...document.body.children].filter(n => !n.inert);
    hidden.forEach(n => { n.inert = true; });
    const unlock = async () => {
      const wait = Math.ceil((get('until', 0) - Date.now()) / 1000);
      if (wait > 0) return void (msg.textContent = 'Try again in ' + wait + ' seconds.');
      if (await hash(pin.value, saved.salt) === saved.hash) {
        set('fails', 0); hidden.forEach(n => { n.inert = false; }); main.inert = false; box.remove(); return;
      }
      const fails = get('fails', 0) + 1;
      set('fails', fails);
      if (fails >= 5) set('until', Date.now() + 30000);
      pin.value = ''; msg.textContent = 'Wrong PIN.';
    };
    pin.onkeydown = e => { if (e.key === 'Enter') unlock(); };
    const forgot = async () => {
      if (!confirm('This logs you out and removes chat keys from this device. You need chat recovery to read old messages. Continue?')) return;
      Object.keys(localStorage).filter(k => /^(vx-|wc-|sb-)/.test(k)).forEach(k => localStorage.removeItem(k));
      indexedDB.deleteDatabase('wc-e2ee');
      await caches.delete('wc-media').catch(() => {});
      location.reload();
    };
    box.append(mk('h2', '', 'WO CHAT locked'), pin, mk('button', 'gold', 'Unlock', unlock), msg, mk('button', '', 'Forgot PIN', forgot));
    document.body.append(box);
    pin.focus();
  }
  let away = 0;
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) away = Date.now();
    else if (away && Date.now() - away > 30000) lock();
  });

  function studio() {
    const s = mk('div', 'sheet'), box = mk('div');
    const row = (label, run) => {
      const b = mk('button', '', label(), async () => { await run(); applyLook(); b.textContent = label(); });
      box.append(b);
    };
    const next = (list, now) => list[(list.indexOf(now) + 1) % list.length];
    box.append(mk('p', '', '👑 VIP Studio'));
    row(() => 'Theme: ' + (localStorage.getItem('wc-vip') || 'Blue'), () => localStorage.setItem('wc-vip', next(Object.keys(THEMES), localStorage.getItem('wc-vip') || 'Blue')));
    row(() => 'Chat wallpaper: ' + get('wall', 'None'), () => set('wall', next(Object.keys(WALLS), get('wall', 'None'))));
    row(() => 'Message size: ' + get('size', 17), () => set('size', next([15, 17, 19, 21], get('size', 17))));
    row(() => 'Privacy blur: ' + (get('private', false) ? 'On' : 'Off'), () => set('private', !get('private', false)));
    row(() => 'App lock: ' + (get('pin', null) ? 'On' : 'Off'), async () => {
      if (get('pin', null)) { if (confirm('Turn off app lock?')) set('pin', null); return; }
      const a = prompt('New PIN (4 to 8 digits)');
      if (a === null) return;
      if (!/^\d{4,8}$/.test(a)) return alert('Use 4 to 8 digits.');
      if (prompt('Type the PIN again') !== a) return alert('The PINs do not match.');
      const salt = crypto.randomUUID();
      set('pin', {salt, hash:await hash(a, salt)});
    });
    row(() => 'Edit quick replies', () => {
      const text = prompt('Quick replies, separated by |', get('quick', ['On my way', 'Call you soon', 'Thank you']).join(' | '));
      if (text !== null) set('quick', text.split('|').map(x => x.trim()).filter(Boolean).slice(0, 8));
    });
    box.append(mk('button', '', 'Close', () => s.remove()));
    s.append(box);
    document.body.append(s);
  }

  /* Starred messages: only message ids are stored, never message text */
  const stars = () => new Set(get('stars', []));
  let onlyStars = false, term = '';
  const filter = () => view.querySelectorAll('.msg').forEach(m => {
    const starred = !!m.woMsg && stars().has(m.woMsg.id);
    m.classList.toggle('vx-star', starred);
    m.classList.toggle('vx-hide', (onlyStars && !starred) || (!!term && !String(m.woMsg?.body || '').toLowerCase().includes(term)));
  });
  window.woIsStar = id => stars().has(id);
  window.woStar = id => { const s = stars(); s.has(id) ? s.delete(id) : s.add(id); set('stars', [...s]); filter(); };

  function exportChat() {
    const name = view.querySelector('.who')?.childNodes[1]?.textContent || 'chat';
    const lines = [...view.querySelectorAll('.msg')].filter(m => m.woMsg && !m.hidden).map(m =>
      new Date(m.woMsg.created_at).toLocaleString() + ' | ' + (m.classList.contains('mine') ? 'Me' : name) + ': ' + (m.woMsg.path ? '[' + m.woMsg.kind + ']' : m.woMsg.body));
    if (!lines.length || !confirm('The exported file is not encrypted. Save it?')) return;
    const a = mk('a');
    a.href = URL.createObjectURL(new Blob([lines.join('\n')], {type:'text/plain'}));
    a.download = 'wochat-' + name + '.txt';
    document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  }

  function decorate() {
    view.querySelectorAll('.msg:not(.big)').forEach(m => {
      const t = m.firstChild;
      if (t?.nodeType === 3 && /^(?:\p{Extended_Pictographic}|\uFE0F|\u200D|\s){1,12}$/u.test(t.textContent)) m.classList.add('big');
    });
    const logout = view.querySelector('.grow > .cell.destructive');
    if (logout && !document.getElementById('wo-vip')) {
      const b = mk('button', 'cell', '👑 VIP Studio', studio);
      b.id = 'wo-vip';
      logout.before(b);
    }
    const composer = view.querySelector('.composer');
    if (!composer || !view.querySelector('.who small')) return;
    if (!view.querySelector('.vx-bar')) {
      onlyStars = false; term = '';
      const bar = mk('div', 'vx-bar'), search = mk('input');
      search.type = 'search'; search.placeholder = 'Search chat';
      search.oninput = () => { term = search.value.trim().toLowerCase(); filter(); };
      const starBtn = mk('button', '', '⭐ Starred', () => { onlyStars = !onlyStars; starBtn.setAttribute('aria-pressed', onlyStars); filter(); });
      bar.append(search, starBtn, mk('button', '', 'Export', exportChat));
      view.querySelector('.head').after(bar);
      const quick = mk('div', 'vx-bar');
      get('quick', ['On my way', 'Call you soon', 'Thank you']).forEach(q => quick.append(mk('button', '', q, () => {
        const input = composer.querySelector('input:not([type=file])');
        input.value = q; input.focus();
      })));
      composer.before(quick);
      const box = view.querySelector('.grow');
      const down = mk('button', 'vx-down', '↓', () => box.scrollTo({top:box.scrollHeight, behavior:'smooth'}));
      down.ariaLabel = 'Latest messages'; down.hidden = true;
      box.addEventListener('scroll', () => { down.hidden = box.scrollHeight - box.scrollTop - box.clientHeight < 200; });
      composer.after(down);
    }
    filter();
  }

  applyLook();
  new MutationObserver(decorate).observe(view, {childList:true, subtree:true});
  decorate();
  lock();
})();
</script>'''

s = open(sys.argv[1], encoding='utf-8').read().replace('\r\n', '\n')
blocks = [m.group(0) for m in re.finditer(r'<script>.*?</script>', s, re.S)]
g = [b for b in blocks if 'async function groups()' in b]
st = [b for b in blocks if 'async function status()' in b]
dead = [b for b in blocks if 'window.WODelete' in b]
vip = [b for b in blocks if 'const VIP = {Blue' in b]
print(len(g), len(st), len(dead), len(vip))
assert g and st and len(vip) == 1, 'This is not the expected version of the file'
for b in g[:-1] + st[:-1] + dead:
    s = s.replace(b, '', 1)
s = s.replace(vip[0], VIP_JS, 1)
s, n = re.subn(r"\n[ \t]*if \(m\.sender === uid\) \{\s*cancelTimer\(\);\s*timer = setTimeout\(.*?\}, 700\);\s*\}", '', s, flags=re.S)
assert n == 1, n
a = "items.push(['🗑 Delete for me'"
assert s.count(a) == 1
s = s.replace(a, "items.push([window.woIsStar?.(m.id) ? '☆ Unstar' : '⭐ Star', () => window.woStar?.(m.id)]);\n    " + a)
s = re.sub(r'<!-- (Paste just before|Replace the older)[^>]*-->', '', s)
with open('index-vip.html', 'w', encoding='utf-8') as output:
    output.write(s)
print('Done: index-vip.html')
