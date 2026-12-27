/* Noah — ortak davranışlar: menü, film penceresi (Google Drive oynatıcısı, izinle), WhatsApp */
(()=>{const $=(s,r=document)=>r.querySelector(s),H=document.documentElement,WA='https://wa.me/905466328339?text=';
const sak={oku(){try{return localStorage.getItem('noah_film')==='1'}catch(e){return false}},yaz(v){try{v?localStorage.setItem('noah_film','1'):localStorage.removeItem('noah_film')}catch(e){}}};let izin=sak.oku();
// eski tasarımın tarayıcıda bıraktığı kayıtlar
try{['noah_snd','kp_asked','noah_ck'].forEach(k=>localStorage.removeItem(k));sessionStorage.removeItem('kp_off')}catch(e){}
const kilit=(v,ic)=>{H.style.overflow=v?'hidden':'';document.querySelectorAll('main,.dip'+(ic?',.ust,.menu':'')).forEach(x=>x.inert=v)};
// menü
const mb=$('#mn'),me=$('#menu');if(mb&&me){const ayar=v=>{me.classList.toggle('ac',v);mb.setAttribute('aria-expanded',v);mb.textContent=v?'Kapat':'Menü';kilit(v)};
 mb.addEventListener('click',()=>ayar(!me.classList.contains('ac')));me.addEventListener('click',e=>e.target.closest('a')&&ayar(false));addEventListener('keydown',e=>{if(e.key==='Escape'&&me.classList.contains('ac')){ayar(false);mb.focus()}})}
// film penceresi. f: {ad,t,d:Drive kimliği | g:görsel yolu, o:en/boy}
const O=$('#oy');let don;
const oynat=(k,f)=>{const i=document.createElement('iframe');i.src='https://drive.google.com/file/d/'+f.d+'/preview';i.allow='autoplay; fullscreen';i.allowFullscreen=true;i.title=f.ad+', '+f.t;k.replaceChildren(i,document.createElement('i'))};
window.noahFilm=(f,e)=>{don=document.activeElement;O.style.setProperty('--x',(e&&e.clientX||innerWidth/2)+'px');O.style.setProperty('--yy',(e&&e.clientY||innerHeight/2)+'px');O.style.setProperty('--o',f.o||.5625);
 O.innerHTML='<div class="k"></div><button class="kp">Kapat</button><p></p>';const k=$('.k',O),p=$('p',O);p.textContent=f.ad+', '+f.t;let od=$('.kp',O);
 if(f.g){const v=new Image;v.src=f.g;v.alt=f.t;k.append(v)}
 else if(izin)oynat(k,f);
 else{const z=document.createElement('div');z.className='izin';z.innerHTML='<p>Film Google\'ın oynatıcısıyla burada açılır. Google bu sırada tarayıcına çerez bırakabilir. Bunu bir kez soruyoruz. <a href="/yasal/cerez-politikasi/">Çerez Politikası</a></p><button>Tamam, filmi aç</button>';k.append(z);od=$('button',z);od.onclick=()=>{izin=true;sak.yaz(true);oynat(k,f);$('.kp',O).focus({preventScroll:true})}}
 void O.offsetWidth;O.classList.add('ac');kilit(true,1);$('.kp',O).onclick=kapat;od.focus({preventScroll:true})};
function kapat(){if(!O.classList.contains('ac'))return;O.classList.remove('ac');kilit(false,1);setTimeout(()=>{if(!O.classList.contains('ac'))O.innerHTML=''},800);don&&don.focus&&don.focus({preventScroll:true})}
addEventListener('keydown',e=>{if(e.key==='Escape')kapat()});
document.addEventListener('click',e=>{const b=e.target.closest('[data-film],[data-gorsel]');if(b)noahFilm({ad:b.dataset.ad,t:b.dataset.t,d:b.dataset.film,g:b.dataset.gorsel,o:b.dataset.o},e)});
// çerez sayfasındaki izin geri alma düğmesi
const ig=$('#izin-geri'),id=$('#izin-durum');if(ig){const yaz=()=>{id.textContent=izin?'Şu an izin verilmiş durumda.':'Şu an izin verilmemiş. Bir film açtığında sorarız.';ig.disabled=!izin};ig.onclick=()=>{izin=false;sak.yaz(false);yaz()};yaz()}
// ana sayfa formu → WhatsApp
const f=$('#form');if(f)f.addEventListener('submit',e=>{e.preventDefault();const v=n=>f.elements[n].value.trim(),er=$('.err',f);if(!v('name')||!v('brand')){er.hidden=false;(v('name')?f.brand:f.elements.name).focus();return}er.hidden=true;
 const m=`Merhaba Noah Reklam Ajansı 👋\n\nAd: ${v('name')}\nMarka: ${v('brand')}\nİhtiyaç: ${v('konu')}\n\n${v('msg')||'Detayları konuşmak istiyorum.'}`;const y=$('.yedek',f);$('pre',y).textContent=m;y.hidden=false;location.href=WA+encodeURIComponent(m)});
const kb=$('#kopya');if(kb)kb.onclick=async()=>{const t=$('.yedek pre').textContent;try{await navigator.clipboard.writeText(t);kb.textContent='Kopyalandı'}catch(e){prompt('Mesajı kopyala:',t)}};
})();
