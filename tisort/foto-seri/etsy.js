// Etsy ilan duzenleyicisinde fotografli seri taslaklarini doldurmak icin yardimcilar.
window.__W=ms=>new Promise(r=>setTimeout(r,ms));
window.__dlg=()=>[...document.querySelectorAll('[role=dialog],[aria-modal=true],.wt-overlay')].filter(x=>x.getBoundingClientRect().width>0).pop();
window.__prep=async L=>{const W=window.__W;
 [...document.querySelectorAll('button')].find(x=>/^Delete all$/i.test(x.innerText.trim())).click();await W(1200);
 let d=window.__dlg();if(!/photos/i.test(d.innerText))throw new Error('dlg');
 [...d.querySelectorAll('button')].find(b=>/^Delete all$/i.test(b.innerText.trim())).click();await W(1500);
 const base='https://raw.githubusercontent.com/ankavasoglu/etsy-gorseller/main/tisort/';const urls=[];
 for(let i=1;i<=L.n;i++)urls.push(['dm/ilan/'+L.sku+'/'+i+'.jpg',L.sku+'-'+i+'.jpg','image/jpeg']);
 if(L.charts)urls.push(['tablolar/renk-tablosu.jpg','color-chart.jpg','image/jpeg'],['tablolar/beden-tablosu-yetiskin.jpg','size-chart-adult.jpg','image/jpeg'],['tablolar/beden-tablosu-cocuk.jpg','size-chart-kids.jpg','image/jpeg']);
 urls.push(['video/ilan-videosu.mp4','heppybirthday-video.mp4','video/mp4']);
 const dt=new DataTransfer();
 for(const [u,n,ty] of urls){const r=await fetch(base+u);if(!r.ok)throw new Error('fetch '+u);dt.items.add(new File([await r.blob()],n,{type:ty}))}
 const ins=document.querySelectorAll('input[type=file]');const i=ins[ins.length-1];i.files=dt.files;i.dispatchEvent(new Event('change',{bubbles:true}));
 const set=(el,v)=>{el.focus();el.select();document.execCommand('insertText',false,v)};
 const ti=document.querySelector('#listing-title-input')||[...document.querySelectorAll('textarea,input')].find(x=>/title/i.test(x.name+x.id));set(ti,L.t);
 const de=[...document.querySelectorAll('textarea')].find(x=>/description/i.test(x.name+x.id));let v=de.value;
 const k=v.indexOf('HOW TO ORDER');if(k<0)throw new Error('no how to order');
 v=L.intro+' Everything that says "YOUR ... HERE" in the photos is replaced with your photo and the text you type.\n\nSEND US YOUR PHOTO\nAfter you order, send your photo through Etsy Messages ("Message seller"). For the best print, use a clear, well lit, close-up photo where the whole face is visible. We cut out the face and place it in the design for you. The face shown in the listing photos is only a sample. '+L.ek+'\n\n'+v.slice(k);
 v=v.replace(/(3\. Type your text in the personalization box[^\n]*?)\.(\n)/,'$1, then send your photo by Etsy message.$2');
 set(de,v);
 const sk=[...document.querySelectorAll('input')].find(x=>/sku/i.test(x.name+x.id));set(sk,L.sku);
 return 'title='+ti.value.length+' sku='+sk.value+' step3='+/send your photo by Etsy message/.test(de.value)};
window.__tags=async()=>{const W=window.__W;const ti=document.querySelector('#listing-tags-input');let sec=ti;
 for(let k=0;k<8;k++){sec=sec.parentElement;if([...sec.querySelectorAll('button')].some(b=>/^Delete all$/i.test(b.innerText.trim())))break}
 const bs=[...sec.querySelectorAll('button')].filter(b=>/^Delete all$/i.test(b.innerText.trim()));
 if(bs.length!==1||sec.querySelector('input[type=file]'))throw new Error('ambiguous delete all '+bs.length);
 bs[0].click();await W(1200);const d=window.__dlg();if(!/tag/i.test(d.innerText))throw new Error('dialog');
 [...d.querySelectorAll('button')].filter(b=>/^Delete/i.test(b.innerText.trim())).pop().click();await W(1200);
 ti.scrollIntoView({block:'center'});ti.focus();return 'focused='+(document.activeElement===ti)};
window.__persAc=async()=>{const sec=[...document.querySelectorAll('button')].find(b=>/Add field/i.test(b.innerText));let p=sec;
 for(let k=0;k<6;k++){p=p.parentElement;const e=[...p.querySelectorAll('button')].find(b=>/edit/i.test(b.getAttribute('aria-label')||''));if(e){e.click();await window.__W(1800);break}}
 const d=window.__dlg();if(!d||!d.querySelector('textarea'))throw new Error('no pers dialog');
 const i=d.querySelectorAll('input:not([type=checkbox]):not([type=radio])')[0];i.focus();i.select();return 'f'};
window.__persTa=()=>{const i=window.__dlg().querySelector('textarea');i.focus();i.select();return 'f'};
window.__persBitir=async()=>{const W=window.__W;const d=window.__dlg();
 const a=d.querySelectorAll('input:not([type=checkbox]):not([type=radio])')[0].value,b=d.querySelector('textarea').value;
 if(a.length!==38||b.length!==108)throw new Error('pers '+a+'|'+b);
 [...d.querySelectorAll('button')].find(x=>/^Done$/i.test(x.innerText.trim())).click();await W(1500);window.scrollTo(0,0);
 const ad=[...document.querySelectorAll('button')].find(x=>/Adjust thumbnails/i.test(x.innerText));ad.scrollIntoView({block:'center'});ad.click();await W(1500);return 'ok'};
window.__kaydet=async()=>{[...document.querySelectorAll('button')].find(x=>/^Save as draft$/i.test(x.innerText.trim())).click();await window.__W(9000);return location.pathname+' '+/successfully|saved/i.test(document.body.innerText)};
'yuklendi'
