/* Noah — ortak davranışlar: menü, film penceresi (kendi oynatıcımız), WhatsApp */
(()=>{const $=(s,r=document)=>r.querySelector(s),H=document.documentElement,WA='https://wa.me/905466328339?text=';
// eski tasarımın tarayıcıda bıraktığı kayıtlar
try{['noah_snd','kp_asked','noah_ck','noah_film'].forEach(k=>localStorage.removeItem(k));sessionStorage.removeItem('kp_off')}catch(e){}
const kilit=(v,ic)=>{H.style.overflow=v?'hidden':'';document.querySelectorAll('main,.dip'+(ic?',.ust,.menu':'')).forEach(x=>x.inert=v)};
// menü
const mb=$('#mn'),me=$('#menu');if(mb&&me){const ayar=v=>{me.classList.toggle('ac',v);mb.setAttribute('aria-expanded',v);mb.textContent=v?'Kapat':'Menü';kilit(v)};
 mb.addEventListener('click',()=>ayar(!me.classList.contains('ac')));me.addEventListener('click',e=>e.target.closest('a')&&ayar(false));addEventListener('keydown',e=>{if(e.key==='Escape'&&me.classList.contains('ac')){ayar(false);mb.focus()}})}
// film penceresi. L: [{ad,t,i,o,z,y,film /assets/ana/f/<i>.mp4 | g:1 (görsel)}] bütün markaların bütün işleri sırayla, n: açılacak iş
const O=$('#oy'),KP=i=>'/assets/ana/d/'+i+'.webp';let don,L=[],n=0;
// oynatıcı: tek video öğesi pencere boyunca kalır, böylece iPhone sonraki filmi de sesli başlatır
const SV=(d,x='')=>`<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}" ${x||'fill="currentColor"'}/></svg>`,CZ='fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"';
const IK={oyna:SV('M7 4v16l13-8Z'),dur:SV('M6 4h4.5v16H6ZM13.5 4H18v16h-4.5Z'),ses:SV('M4 9.5h3.5L12 5.5v13l-4.5-4H4ZM15.5 9a4.2 4.2 0 0 1 0 6M18 6.2a8.2 8.2 0 0 1 0 11.6',CZ),sus:SV('M4 9.5h3.5L12 5.5v13l-4.5-4H4ZM16 9.5l5 5M21 9.5l-5 5',CZ),tam:SV('M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5',CZ)};
const sn=t=>{t=Math.floor(t||0);return Math.floor(t/60)+':'+String(t%60).padStart(2,'0')};let V,OC;
const kur=()=>{V=document.createElement('video');V.playsInline=true;V.setAttribute('playsinline','');V.preload='auto';OC=document.createElement('div');OC.className='oc';
 OC.innerHTML='<input type="range" min="0" max="1000" value="0" step="1" aria-label="Filmde ileri geri git"><div><button class="od"></button><time></time><button class="os"></button><button class="ot" aria-label="Tam ekran"></button></div>';
 const r=$('input',OC),od=$('.od',OC),os=$('.os',OC),t=$('time',OC),K=()=>V.parentNode;let z,cek=false;$('.ot',OC).innerHTML=IK.tam;
 const gor=()=>{const k=K();if(!k)return;k.classList.add('gr');clearTimeout(z);z=setTimeout(()=>{if(!V.paused&&!cek)k.classList.remove('gr')},2600)};
 const yaz=()=>{od.innerHTML=V.paused?IK.oyna:IK.dur;od.setAttribute('aria-label',V.paused?'Oynat':'Durdur');os.innerHTML=V.muted?IK.sus:IK.ses;os.setAttribute('aria-label',V.muted?'Sesi aç':'Sesi kapat');const k=K();k&&k.classList.toggle('dk',V.paused);gor()};
 const cub=()=>{const o=V.duration?V.currentTime/V.duration:0;if(!cek)r.value=o*1000;r.style.setProperty('--p',r.value/10+'%');t.innerHTML=sn(V.currentTime)+'<i> / '+sn(V.duration)+'</i>'};
 V.baslat=()=>{const p=V.play();p&&p.catch(()=>yaz())};const cevir=()=>V.paused?V.baslat():V.pause();
 V.onplay=V.onpause=V.onvolumechange=yaz;V.ontimeupdate=V.onloadedmetadata=V.onended=cub;V.onclick=od.onclick=cevir;V.onpointermove=gor;os.onclick=()=>{V.muted=!V.muted};
 V.onwaiting=()=>K()&&K().classList.add('bk');V.onplaying=V.oncanplay=()=>K()&&K().classList.remove('bk');V.onerror=()=>{const k=K();if(k&&V.getAttribute('src')){k.classList.remove('bk');k.classList.add('dk','gr')}};
 r.oninput=()=>{cek=true;if(V.duration)V.currentTime=r.value/1000*V.duration;cub();gor()};r.onchange=()=>{cek=false;gor()};
 $('.ot',OC).onclick=()=>{const k=K();if(document.fullscreenElement)document.exitFullscreen();else if(k.requestFullscreen)k.requestFullscreen().catch(()=>{});else if(V.webkitEnterFullscreen)V.webkitEnterFullscreen()};
 V.temiz=()=>{V.pause();V.removeAttribute('src');V.load()};V.bas=yaz;V.cub=cub};
const oynat=(k,f)=>{if(!V)kur();V.poster=KP(f.i);V.setAttribute('aria-label',f.ad+', '+f.t);V.src='/assets/ana/f/'+f.i+'.mp4';k.classList.add('bk');k.append(V,OC);V.cub();V.baslat();V.bas()};
const goster=yon=>{const f=L[n],k=$('.k',O),M=L.filter(x=>x.ad===f.ad),s=M.indexOf(f),st=$('.kc',O);O.style.setProperty('--o',f.o||.5625);O.style.setProperty('--oz',f.z||'#000');O.style.setProperty('--oy',f.y||'#fff');
 $('.bl b',O).textContent=f.ad;$('.bl span',O).textContent=f.t+(M.length>1?', '+(s+1)+'/'+M.length:'');k.replaceChildren();if(f.g){const v=new Image;v.src=KP(f.i);v.alt=f.t;k.append(v)}
 k.className='k';if(f.g){V&&V.temiz()}else oynat(k,f);
 st.replaceChildren(...M.map(x=>{const b=document.createElement('button'),r=new Image;r.src='/assets/ana/k/'+x.i+'.webp';r.loading='lazy';r.alt='';b.append(r);b.setAttribute('aria-label',x.t);b.style.setProperty('--ko',x.o||.5625);if(x===f)b.setAttribute('aria-current','true');b.onclick=()=>{n=L.indexOf(x);goster(1)};return b}));
 const sn=L[(L.indexOf(M[M.length-1])+1)%L.length];if(sn.ad!==f.ad){const b=document.createElement('button');b.className='sr';b.style.cssText=`--z:${sn.z};--y:${sn.y}`;b.innerHTML='<small>Sıradaki marka</small>';b.append(sn.ad);b.onclick=()=>{n=L.indexOf(sn);goster(1)};st.append(b)}
 const c=$('[aria-current]',st);st.scrollLeft=Math.max(0,c.offsetLeft-st.clientWidth/2+c.offsetWidth/2);
 if(yon&&k.animate)k.animate([{transform:`translateX(${yon*70}px) rotate(${yon*5}deg)`,opacity:0},{transform:'none',opacity:1}],{duration:480,easing:'cubic-bezier(.2,1.5,.4,1)'})};
const git=y=>{if(L.length<2)return;n=(n+y+L.length)%L.length;goster(y)};
window.noahFilm=(liste,no,e)=>{L=liste;n=no;don=document.activeElement;O.style.setProperty('--x',(e&&e.clientX||innerWidth/2)+'px');O.style.setProperty('--yy',(e&&e.clientY||innerHeight/2)+'px');
 const ok=d=>`<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}" fill="none" stroke="currentColor" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
 O.innerHTML=`<div class="bl"><p><b></b><span></span></p><button class="kp">Kapat</button></div><div class="sah"><div class="k"></div></div><div class="alt"><button class="ok" aria-label="Önceki">${ok('M15 4 7 12l8 8')}</button><div class="kc"></div><button class="ok" aria-label="Sonraki">${ok('m9 4 8 8-8 8')}</button></div>`;
 const[a,b]=O.querySelectorAll('.ok');a.onclick=()=>git(-1);b.onclick=()=>git(1);$('.kp',O).onclick=kapat;goster(0);
 void O.offsetWidth;O.classList.add('ac');kilit(true,1);$('.kp',O).focus({preventScroll:true})};
function kapat(){if(!O.classList.contains('ac'))return;O.classList.remove('ac');if(document.fullscreenElement)document.exitFullscreen();V&&V.temiz();kilit(false,1);setTimeout(()=>{if(!O.classList.contains('ac'))O.innerHTML=''},800);don&&don.focus&&don.focus({preventScroll:true})}
addEventListener('keydown',e=>{if(!O.classList.contains('ac'))return;if(e.key==='Escape')kapat();if(e.target.type==='range')return;if(e.key==='ArrowRight')git(1);if(e.key==='ArrowLeft')git(-1)});
{let x0=null,y0;O.addEventListener('touchstart',e=>{x0=e.target.closest('.kc,.oc')||document.fullscreenElement?null:e.touches[0].clientX;y0=e.touches[0].clientY},{passive:true});O.addEventListener('touchend',e=>{if(x0===null)return;const t=e.changedTouches[0],d=t.clientX-x0;if(Math.abs(d)>50&&Math.abs(d)>Math.abs(t.clientY-y0)*1.4)git(d<0?1:-1);x0=null},{passive:true})}
document.addEventListener('click',e=>{const b=e.target.closest('[data-is]');if(!b)return;const H=[...document.querySelectorAll('[data-is]')];noahFilm(H.map(x=>{const s=getComputedStyle(x),v=x.dataset;return{ad:v.ad,t:v.t,i:v.is,g:!('film'in v),o:+v.o,z:s.getPropertyValue('--z').trim(),y:s.getPropertyValue('--y').trim()}}),H.indexOf(b),e)});
// ana sayfa formu → WhatsApp
const f=$('#form');if(f)f.addEventListener('submit',e=>{e.preventDefault();const v=n=>f.elements[n].value.trim(),er=$('.err',f);if(!v('name')||!v('brand')){er.hidden=false;(v('name')?f.brand:f.elements.name).focus();return}er.hidden=true;
 const m=`Merhaba Noah Reklam Ajansı 👋\n\nAd: ${v('name')}\nMarka: ${v('brand')}\nİhtiyaç: ${v('konu')}\n\n${v('msg')||'Detayları konuşmak istiyorum.'}`;const y=$('.yedek',f);$('pre',y).textContent=m;y.hidden=false;location.href=WA+encodeURIComponent(m)});
const kb=$('#kopya');if(kb)kb.onclick=async()=>{const t=$('.yedek pre').textContent;try{await navigator.clipboard.writeText(t);kb.textContent='Kopyalandı'}catch(e){prompt('Mesajı kopyala:',t)}};
})();
