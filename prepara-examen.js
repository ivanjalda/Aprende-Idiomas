(function(){
var P=new URLSearchParams(location.search).get('lang')||localStorage.getItem('ai:ui')||((navigator.language||'es').slice(0,2));
var en=String(P).slice(0,2)==='en';
var T=en?{h:'Prepare your exam',p:'Official exams, guides and a timed practice test. Free to start.',a:'IELTS or TOEFL: which one?',b:'DELE (Spanish)',c:'Cambridge B2 First',d:'All exams',e:'Take the free timed practice test'}:{h:'Prepara tu examen',p:'Exámenes oficiales, guías y un simulacro con reloj. Gratis para empezar.',a:'IELTS o TOEFL: ¿cuál?',b:'DELE (español)',c:'Cambridge B2 First',d:'Todos los exámenes',e:'Haz el simulacro gratis con reloj'};
function put(){var app=document.getElementById('app');if(!app||document.getElementById('prepExamen'))return;var s=app.querySelector('.sim-cta');if(!s||!app.querySelector('.elige'))return;
var d=document.createElement('section');d.id='prepExamen';d.className='card';d.style.cssText='width:100%;box-sizing:border-box;margin:12px 0';
d.innerHTML='<h2 style="margin:0 0 6px">🎓 '+T.h+'</h2><p style="margin:0 0 10px">'+T.p+'</p><div style="display:flex;flex-wrap:wrap;gap:8px"><a class="btn sm" href="guias/ielts-o-toefl.html">'+T.a+'</a><a class="btn sm" href="#idioma/es/examenes">'+T.b+'</a><a class="btn sm" href="guias/cambridge-b2-first.html">'+T.c+'</a><a class="btn sm" href="#examenes">'+T.d+'</a><a class="btn primary sm" href="#simulacro">'+T.e+'</a></div>';
s.insertAdjacentElement('afterend',d);}
var t;new MutationObserver(function(){clearTimeout(t);t=setTimeout(put,50);}).observe(document.documentElement,{childList:true,subtree:true});
put();})();
