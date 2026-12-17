// Etsy ilan editoru (kopya sayfasi) yardimcilari - AmberNookGifts.
// Kullanim (Claude in Chrome): sessionStorage.__v = await (await fetch(RAW + '/tisort/araclar/etsy-kopya.js')).text()
// her kopya sayfasinda: eval(sessionStorage.__v); __go({base: RAW, json: 'tisort/valentine-foto/ilanlar.json', i: 0, tip: 'tisort'})
// sonuc window.__r icinde; kontrol sonrasi __kaydet() "Save as draft" tiklar (Publish dugmesine dokunmaz).
window.__W = ms => new Promise(r => setTimeout(r, ms));
window.__set = (el, v) => { const p = el.tagName == 'TEXTAREA' ? HTMLTextAreaElement.prototype : (el.tagName == 'SELECT' ? HTMLSelectElement.prototype : HTMLInputElement.prototype);
  Object.getOwnPropertyDescriptor(p, 'value').set.call(el, v); el.dispatchEvent(new Event('input', {bubbles: true})); el.dispatchEvent(new Event('change', {bubbles: true})); };
window.__dlg = () => [...document.querySelectorAll('[role=dialog],[aria-modal=true]')].filter(d => d.offsetParent !== null);
window.__fotoSay = () => document.querySelectorAll('#field-listingImages [data-testid=image-delete-button]').length;
window.__go = async (o) => { window.__r = 'calisiyor'; try {
  const W = __W, L = await (await fetch(o.base + '/' + o.json)).json(), x = L[o.i], log = [];
  // 1) fotograflari sil (video kalir)
  for (let k = 0; k < 30; k++) { const b = document.querySelector('#field-listingImages [data-testid=image-delete-button]'); if (!b) break;
    (b.shadowRoot && b.shadowRoot.querySelector('button') || b).click(); await W(450); }
  log.push('silindi:' + __fotoSay());
  // 2) yeni fotograflar
  const urls = []; for (let n = 1; n <= x.n; n++) urls.push(o.base + '/mockup-amber/cikti/' + x.sku + '/' + n + '.jpg');
  (o.ek || []).forEach(u => urls.push(o.base + '/' + u));
  const dt = new DataTransfer();
  for (let n = 0; n < urls.length; n++) { const bl = await (await fetch(urls[n])).blob(); dt.items.add(new File([bl], x.sku + '-' + (n + 1) + '.jpg', {type: 'image/jpeg'})); }
  const inp = [...document.querySelectorAll('input[name=listing-media-upload]')].pop() || [...document.querySelectorAll('input[type=file]')].pop();  // video yoksa bos durumda adsiz input inp.files = dt.files; inp.dispatchEvent(new Event('change', {bubbles: true}));
  // 3) baslik, aciklama, SKU
  __set(document.querySelector('#listing-title-input'), x.t);
  const ta = document.querySelector('#listing-description-textarea'); let d = ta.value; const k = d.indexOf('\n\n');
  d = x.intro + (o.tip == 'tisort' ? ' Everything that says "YOUR ..." in the photos (photo, name, year) is replaced with yours.' : '') + d.slice(k);
  if (x.ek) d = d.replace('One photo per shirt.', x.ek);
  __set(ta, d); __set(document.querySelector('#listing-sku-input'), x.sku);
  // 4) etiketler
  const ft = document.querySelector('#field-tags');
  if (ft.querySelector('ul li button')) { [...ft.querySelectorAll('button')].find(b => b.textContent.trim() == 'Delete all').click(); await W(700);
    const dd = __dlg().find(q => q.innerText.includes('Delete all tags')); [...dd.querySelectorAll('button')].find(b => b.textContent.trim() == 'Delete all').click(); await W(700); }
  __set(document.querySelector('#listing-tags-input'), x.tags); await W(300); document.querySelector('#listing-tags-button').click(); await W(900);
  log.push('etiket:' + ft.querySelectorAll('ul li button').length);
  // 5) kisisellestirme
  const its = [...document.querySelectorAll('[data-testid=personalization-questions-item]')];
  const ac = async (it, fn) => { it.querySelectorAll('button')[0].click(); await W(1100); const g = __dlg().find(q => q.querySelector('#field-personalizationQuestions-instructions'));
    await fn(g); await W(300); [...g.querySelectorAll('button')].find(b => b.textContent.trim() == 'Done').click(); await W(900); };
  const metin = its.find(t => /Text box/.test(t.innerText)), dosya = its.find(t => /File upload/.test(t.innerText));
  if (metin) await ac(metin, async g => { __set(g.querySelector('#field-personalizationQuestions-instructions'), x.pers);
    const c = g.querySelector('#field-personalizationQuestions-isRequiredCheckbox'), ops = /^(Optional|No text needed)/.test(x.pers); if (c && c.checked == ops) c.click(); });
  if (dosya && x.files) await ac(dosya, async g => { __set(g.querySelector('#field-personalizationQuestions-numberOfFiles'), String(x.files)); });
  log.push('kisi:' + [...document.querySelectorAll('[data-testid=personalization-questions-item]')].map(t => t.innerText.replace(/\n+/g, ' | ').slice(0, 60)).join(' || '));
  // 6) yukleme bitene kadar bekle
  for (let k = 0; k < 60 && __fotoSay() < urls.length; k++) await W(2000);
  await W(3000);
  window.__r = JSON.stringify({sku: x.sku, foto: __fotoSay(), beklenen: urls.length, baslik: document.querySelector('#listing-title-input').value.length,
    skuAlan: document.querySelector('#listing-sku-input').value, log});
} catch (e) { window.__r = 'HATA ' + e.message + ' ' + (e.stack || '').slice(0, 300); } };
window.__kaydet = () => { const b = [...document.querySelectorAll('button')].filter(q => /^(Save as draft|Save draft)$/.test(q.textContent.trim())); if (b.length != 1) return 'dugme sayisi ' + b.length; b[0].click(); return 'tiklandi'; };
