/* Согласие на cookie и Яндекс Метрика: счётчик загружается только после «Принять» */
(function(){var K='ck_consent',ID=115299969,mem=null;
function get(){try{return localStorage.getItem(K)}catch(e){return mem}}
function put(v){mem=v;try{localStorage.setItem(K,v)}catch(e){}}
function load(){if(window.__ymOn)return;window.__ymOn=1;
window.ym=window.ym||function(){(window.ym.a=window.ym.a||[]).push(arguments)};window.ym.l=1*new Date();
var s=document.createElement('script');s.async=true;s.src='https://mc.yandex.ru/metrika/tag.js?id='+ID;document.head.appendChild(s);
window.ym(ID,'init',{clickmap:true,trackLinks:true,accurateTrackBounce:true,webvisor:true,trackHash:true})}
var c=get();if(c==='yes')return load();if(c==='no')return;
var st=document.createElement('style');st.textContent='.ckc{position:fixed;left:12px;right:12px;bottom:12px;max-width:460px;z-index:9999;background:#fff;color:#1d2433;border:1px solid #d9dde3;border-radius:14px;box-shadow:0 8px 30px rgba(0,0,0,.2);padding:16px;font:14px/1.45 system-ui,sans-serif}.ckc p{margin:0 0 12px}.ckc div{display:flex;gap:8px}.ckc button{flex:1;min-height:44px;border-radius:10px;border:1px solid #b04a08;background:#fff;color:#b04a08;font:600 14px system-ui,sans-serif;cursor:pointer}.ckc .ok{background:#b04a08;color:#fff}';
var d=document.createElement('section');d.className='ckc';d.setAttribute('aria-label','Согласие на cookie');
d.innerHTML='<p>С вашего согласия мы подключим Яндекс Метрику. Она использует cookie и записывает действия на страницах, чтобы мы могли улучшать сайт. Без согласия сайт тоже работает.</p><div><button type="button" data-v="no">Отклонить</button><button type="button" class="ok" data-v="yes">Принять</button></div>';
d.addEventListener('click',function(e){var v=e.target.getAttribute('data-v');if(!v)return;put(v);d.remove();if(v==='yes')load()});
document.head.appendChild(st);document.body.appendChild(d)})();
