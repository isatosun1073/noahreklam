/* Noah — ortak davranışlar: menü, film penceresi (Google Drive oynatıcısı, izinle), WhatsApp */
(()=>{const $=(s,r=document)=>r.querySelector(s),H=document.documentElement,WA='https://wa.me/905466328339?text=';
const sak={oku(){try{return localStorage.getItem('noah_film')==='1'}catch(e){return false}},yaz(v){try{v?localStorage.setItem('noah_film','1'):localStorage.removeItem('noah_film')}catch(e){}}};let izin=sak.oku();
// eski tasarımın tarayıcıda bıraktığı kayıtlar
try{['noah_snd','kp_asked','noah_ck'].forEach(k=>localStorage.removeItem(k));sessionStorage.removeItem('kp_off')}catch(e){}
const kilit=(v,ic)=>{H.style.overflow=v?'hidden':'';document.querySelectorAll('main,.dip'+(ic?',.ust,.menu':'')).forEach(x=>x.inert=v)};
// menü
const mb=$('#mn'),me=$('#menu');if(mb&&me){const ayar=v=>{me.classList.toggle('ac',v);mb.setAttribute('aria-expanded',v);mb.textContent=v?'Kapat':'Menü';kilit(v)};
 mb.addEventListener('click',()=>ayar(!me.classList.contains('ac')));me.addEventListener('click',e=>e.target.closest('a')&&ayar(false));addEventListener('keydown',e=>{if(e.key==='Escape'&&me.classList.contains('ac')){ayar(false);mb.focus()}})}
// film penceresi. L: [{ad,t,i,o,z,y,d:Drive kimliği | g:1 (görsel)}] bütün markaların bütün işleri sırayla, n: açılacak iş
const O=$('#oy'),KP=i=>'/assets/ana/d/'+i+'.webp';let don,L=[],n=0;
const oynat=(k,f)=>{const i=document.createElement('iframe'),b=document.createElement('i');i.src='https://drive.google.com/file/d/'+f.d+'/preview';i.allow='autoplay; fullscreen';i.allowFullscreen=true;i.title=f.ad+', '+f.t;i.onload=()=>i.classList.add('hz');k.append(i,b);
 // Drive oynatıcısı 320x300'den küçük pencerede kayıyor, telefonda kısa kenar 520'den azsa düğmeleri filmin ortasına yığıyor: büyük açıp pencereye oranla küçültüyoruz
 const olc=()=>{const w=k.clientWidth,h=k.clientHeight;if(!w||!h)return;const s=Math.max(1,(matchMedia('(pointer:coarse)').matches?520:330)/Math.min(w,h));i.style.width=w*s+'px';i.style.height=h*s+'px';i.style.transform=s>1?`scale(${1/s})`:'';b.style.zoom=1/s};
 olc();if(window.ResizeObserver){const r=new ResizeObserver(()=>i.isConnected?olc():r.disconnect());r.observe(k)}};
const goster=yon=>{const f=L[n],k=$('.k',O),M=L.filter(x=>x.ad===f.ad),s=M.indexOf(f),st=$('.kc',O);O.style.setProperty('--o',f.o||.5625);O.style.setProperty('--oz',f.z||'#000');O.style.setProperty('--oy',f.y||'#fff');
 $('.bl b',O).textContent=f.ad;$('.bl span',O).textContent=f.t+(M.length>1?', '+(s+1)+'/'+M.length:'');k.replaceChildren();const v=new Image;v.src=KP(f.i);v.alt=f.g?f.t:'';k.append(v);
 if(!f.g){if(izin)oynat(k,f);else{const z=document.createElement('div');z.className='izin';z.innerHTML='<p>Film Google\'ın oynatıcısıyla burada açılır. Google bu sırada tarayıcına çerez bırakabilir. Bunu bir kez soruyoruz. <a href="/yasal/cerez-politikasi/">Çerez Politikası</a></p><button>Tamam, filmi aç</button>';k.append(z);$('button',z).onclick=()=>{izin=true;sak.yaz(true);z.remove();oynat(k,L[n]);$('.kp',O).focus({preventScroll:true})}}}
 st.replaceChildren(...M.map(x=>{const b=document.createElement('button'),r=new Image;r.src='/assets/ana/k/'+x.i+'.webp';r.loading='lazy';r.alt='';b.append(r);b.setAttribute('aria-label',x.t);b.style.setProperty('--ko',x.o||.5625);if(x===f)b.setAttribute('aria-current','true');b.onclick=()=>{n=L.indexOf(x);goster(1)};return b}));
 const sn=L[(L.indexOf(M[M.length-1])+1)%L.length];if(sn.ad!==f.ad){const b=document.createElement('button');b.className='sr';b.style.cssText=`--z:${sn.z};--y:${sn.y}`;b.innerHTML='<small>Sıradaki marka</small>';b.append(sn.ad);b.onclick=()=>{n=L.indexOf(sn);goster(1)};st.append(b)}
 const c=$('[aria-current]',st);st.scrollLeft=Math.max(0,c.offsetLeft-st.clientWidth/2+c.offsetWidth/2);
 if(yon&&k.animate)k.animate([{transform:`translateX(${yon*70}px) rotate(${yon*5}deg)`,opacity:0},{transform:'none',opacity:1}],{duration:480,easing:'cubic-bezier(.2,1.5,.4,1)'})};
const git=y=>{if(L.length<2)return;n=(n+y+L.length)%L.length;goster(y)};
window.noahFilm=(liste,no,e)=>{L=liste;n=no;don=document.activeElement;O.style.setProperty('--x',(e&&e.clientX||innerWidth/2)+'px');O.style.setProperty('--yy',(e&&e.clientY||innerHeight/2)+'px');
 const ok=d=>`<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}" fill="none" stroke="currentColor" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
 O.innerHTML=`<div class="bl"><p><b></b><span></span></p><button class="kp">Kapat</button></div><div class="sah"><div class="k"></div></div><div class="alt"><button class="ok" aria-label="Önceki">${ok('M15 4 7 12l8 8')}</button><div class="kc"></div><button class="ok" aria-label="Sonraki">${ok('m9 4 8 8-8 8')}</button></div>`;
 const[a,b]=O.querySelectorAll('.ok');a.onclick=()=>git(-1);b.onclick=()=>git(1);$('.kp',O).onclick=kapat;goster(0);
 void O.offsetWidth;O.classList.add('ac');kilit(true,1);($('.izin button',O)||$('.kp',O)).focus({preventScroll:true})};
function kapat(){if(!O.classList.contains('ac'))return;O.classList.remove('ac');kilit(false,1);setTimeout(()=>{if(!O.classList.contains('ac'))O.innerHTML=''},800);don&&don.focus&&don.focus({preventScroll:true})}
addEventListener('keydown',e=>{if(!O.classList.contains('ac'))return;if(e.key==='Escape')kapat();if(e.key==='ArrowRight')git(1);if(e.key==='ArrowLeft')git(-1)});
{let x0=null,y0;O.addEventListener('touchstart',e=>{x0=e.target.closest('.kc')?null:e.touches[0].clientX;y0=e.touches[0].clientY},{passive:true});O.addEventListener('touchend',e=>{if(x0===null)return;const t=e.changedTouches[0],d=t.clientX-x0;if(Math.abs(d)>50&&Math.abs(d)>Math.abs(t.clientY-y0)*1.4)git(d<0?1:-1);x0=null},{passive:true})}
document.addEventListener('click',e=>{const b=e.target.closest('[data-is]');if(!b)return;const H=[...document.querySelectorAll('[data-is]')];noahFilm(H.map(x=>{const s=getComputedStyle(x),v=x.dataset;return{ad:v.ad,t:v.t,i:v.is,d:v.film,g:!v.film,o:+v.o,z:s.getPropertyValue('--z').trim(),y:s.getPropertyValue('--y').trim()}}),H.indexOf(b),e)});
// çerez sayfasındaki izin geri alma düğmesi
const ig=$('#izin-geri'),id=$('#izin-durum');if(ig){const yaz=()=>{id.textContent=izin?'Şu an izin verilmiş durumda.':'Şu an izin verilmemiş. Bir film açtığında sorarız.';ig.disabled=!izin};ig.onclick=()=>{izin=false;sak.yaz(false);yaz()};yaz()}
// ana sayfa formu → WhatsApp
const f=$('#form');if(f)f.addEventListener('submit',e=>{e.preventDefault();const v=n=>f.elements[n].value.trim(),er=$('.err',f);if(!v('name')||!v('brand')){er.hidden=false;(v('name')?f.brand:f.elements.name).focus();return}er.hidden=true;
 const m=`Merhaba Noah Reklam Ajansı 👋\n\nAd: ${v('name')}\nMarka: ${v('brand')}\nİhtiyaç: ${v('konu')}\n\n${v('msg')||'Detayları konuşmak istiyorum.'}`;const y=$('.yedek',f);$('pre',y).textContent=m;y.hidden=false;location.href=WA+encodeURIComponent(m)});
const kb=$('#kopya');if(kb)kb.onclick=async()=>{const t=$('.yedek pre').textContent;try{await navigator.clipboard.writeText(t);kb.textContent='Kopyalandı'}catch(e){prompt('Mesajı kopyala:',t)}};
})();
