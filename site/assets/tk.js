(function(){
var CS=document.currentScript;
var R=document.documentElement,S=["auto","light","dark","oled","dusk","mangosteen","classic"],IC={auto:'<circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 0 1 0 16z" fill="currentColor"/>',light:'<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',dark:'<path d="M20 14.5A8 8 0 0 1 9.5 4 8 8 0 1 0 20 14.5z"/>',oled:'<path d="M20 14.5A8 8 0 0 1 9.5 4 8 8 0 1 0 20 14.5z" fill="currentColor"/>',dusk:'<path d="M3 18h18M7 18a5 5 0 0 1 10 0M12 6v3M5.6 10.6 7 12M18.4 10.6 17 12"/>',mangosteen:'<circle cx="12" cy="14" r="7"/><path d="M9 7.5l3 1.5 3-1.5M12 9V4"/>',classic:'<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M8 7h7"/>'},Z=[1,1.12,1.25,1.4];
// Chữ giao diện ở i18n/<mã>.json, danh sách ngôn ngữ ở i18n/languages.json (bảng cấu hình duy nhất). Người đọc chỉ tải tệp chữ của ngôn ngữ mình; thiếu khoá thì lấy từ ngôn ngữ dự phòng.
var BASE=CS&&CS.src?CS.src.replace(/tk\.js.*$/,""):"/assets/";
function J(f){return fetch(BASE+"i18n/"+f+".json",{cache:"no-cache"}).then(function(r){if(!r.ok)throw 0;return r.json()})}
var N={skins:[],sizes:[],fonts:[]},CFG={languages:[]};
var CODE=(R.lang||"").toLowerCase();// mã ngôn ngữ của trang (vi, en, zh-hant, zh-hans...); ngôn ngữ lạ thì lấy mặc định sau khi nạp bảng cấu hình
// Điền mẫu chữ: {tên} thay bằng giá trị; {tên:số ít|số nhiều} chọn theo giá trị (số bằng 1 thì chọn nhánh đầu, đúng/sai thì sai chọn nhánh đầu)
function fmt(s,v){return s.replace(/\{(\w+)(?::([^|}]*)\|([^}]*))?\}/g,function(m,k,a,b){var x=v[k];if(a===undefined)return x;return(typeof x==="boolean"?x:x!==1)?b:a})}
// Ngôn ngữ dịch: câu mới chưa có thì tạm lấy câu dự phòng (tiếng Anh). Bảng names và nhánh số ít (_one) không bù, vì thiếu là chủ ý.
function merge(f,s){var o={},k;for(k in f)if(!/_one$/.test(k))o[k]=f[k];for(k in s)o[k]=k!=="names"&&f[k]&&s[k]&&typeof s[k]==="object"&&!Array.isArray(s[k])?merge(f[k],s[k]):s[k];return o}
var ready=J("languages").catch(function(){return CFG}).then(function(c){CFG=c;var dl=CODE,m=(c.languages||[]).filter(function(x){return x.hreflang.toLowerCase()===dl})[0],code=m?m.code:c["default"]||"vi";CODE=code;window.tk.code=code;
var fb=c.fallback||"en";return J(code).catch(function(){return null}).then(function(s){if(s&&!s.partial&&(code===c["default"]||code===fb))return s;return J(fb).catch(function(){return{}}).then(function(f){return merge(f,s||{})})})}).then(function(s){Object.keys(s).forEach(function(k){N[k]=s[k]})});
function g(k,d){try{return localStorage.getItem(k)||d}catch(e){return d}}function p(k,v){try{localStorage.setItem(k,v)}catch(e){}}
var sk=g("dw-skin","auto"),zi=+g("dw-zoom","0")||0,fo=g("dw-font","serif");
function ap(){if(sk==="auto")R.removeAttribute("data-skin");else R.setAttribute("data-skin",sk);R.setAttribute("data-font",fo);document.querySelectorAll("main,footer").forEach(function(e){e.style.zoom=Z[zi]})}
ap();
// Cổng cho reader.js (hộp Cài đặt đọc, ô tìm): dùng chung biểu tượng, tên nền và hàm áp dụng
window.tk={IC:IC,N:N,S:S,ready:ready,fmt:fmt,code:CODE,cfg:function(){return CFG},set:function(o){if(o.skin!=null)sk=o.skin;if(o.zoom!=null)zi=+o.zoom;if(o.font!=null)fo=o.font;ap()}};
// reader.js dùng tk.N nên chỉ nạp sau khi chữ giao diện về tới
if(CS&&CS.src&&typeof HTMLDialogElement==="function")ready.then(function(){var rs=document.createElement("script");rs.src=BASE+"reader.js";rs.defer=true;document.head.appendChild(rs)});
function mk(btn,menu,fill){btn.addEventListener("click",function(e){e.stopPropagation();var o=menu.hidden;document.querySelectorAll(".menu").forEach(function(m){m.hidden=true});menu.hidden=!o;btn.setAttribute("aria-expanded",String(o));if(o)ready.then(fill)})}
function row(m,t,on,fn,dot){var b=document.createElement("button");b.type="button";b.setAttribute("aria-pressed",String(on));if(dot){var d=document.createElementNS("http://www.w3.org/2000/svg","svg");d.setAttribute("viewBox","0 0 24 24");d.setAttribute("aria-hidden","true");d.innerHTML=dot;b.appendChild(d)}b.appendChild(document.createTextNode(t));b.addEventListener("click",function(e){e.stopPropagation();fn();ap();m.hidden=true});m.appendChild(b)}
var sb=document.getElementById("skin-btn"),sm=document.getElementById("skin-menu"),rb=document.getElementById("read-btn"),rm=document.getElementById("read-menu");
mk(sb,sm,function(){sm.textContent="";var h=document.createElement("b");h.textContent=N.skin;sm.appendChild(h);S.forEach(function(s,i){row(sm,N.skins[i],sk===s,function(){sk=s;p("dw-skin",s)},IC[s])})});
mk(rb,rm,function(){rm.textContent="";var h=document.createElement("b");h.textContent=N.read;rm.appendChild(h);N.sizes.forEach(function(t,i){row(rm,t,zi===i,function(){zi=i;p("dw-zoom",i)})});["serif","sans","system"].forEach(function(f,i){row(rm,N.fonts[i],fo===f,function(){fo=f;p("dw-font",f)})})});
// Chọn ngôn ngữ: một nút địa cầu thay cho nhóm liên kết VI | EN. Nhóm cũ vẫn nằm trong trang (ẩn) làm nguồn địa chỉ từng bản và làm lối dự phòng khi tắt JavaScript; hộp xổ xuống đọc lại nhóm ấy mỗi lần mở nên vẫn đúng khi trang đổi dấu aria-current.
var ls=document.querySelector("header.top .langs");
if(ls){var lb=document.createElement("button"),lm=document.createElement("div"),lh=ls.parentNode;
lb.className="btn";lb.id="lang-btn";lb.type="button";lb.setAttribute("aria-expanded","false");lb.setAttribute("aria-label",ls.getAttribute("aria-label")||"Language");
lb.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/></svg>';
lm.className="menu";lm.id="lang-menu";lm.hidden=true;
lh.insertBefore(lb,ls);ls.style.display="none";lh.appendChild(lm);
ready.then(function(){if(N.lang){lb.setAttribute("aria-label",N.lang);lb.title=N.lang}});
mk(lb,lm,function(){lm.textContent="";var h=document.createElement("b");h.textContent=N.lang||"Language";lm.appendChild(h);
var A=[].slice.call(ls.querySelectorAll("a[hreflang]"));
(CFG.languages||[]).forEach(function(c){if(!c.live)return;var a=A.filter(function(x){return x.getAttribute("hreflang").toLowerCase()===c.hreflang.toLowerCase()})[0];if(!a)return;
var i=document.createElement("a");i.setAttribute("href",a.getAttribute("href"));i.setAttribute("hreflang",c.hreflang);i.lang=c.hreflang;if(c.badge){var g=document.createElement("span");g.className="lg-badge";g.setAttribute("aria-hidden","true");g.textContent=c.badge;i.appendChild(g)}i.appendChild(document.createTextNode(c.name));if(a.getAttribute("aria-current")==="true")i.setAttribute("aria-current","true");i.addEventListener("click",function(){p("dw-lang",c.code)});lm.appendChild(i)});place()});
// Hộp ngôn ngữ đứng ngay dưới nút địa cầu, canh giữa nút và không tràn mép màn hình
function place(){if(lm.hidden)return;var p=lm.offsetParent||document.documentElement,o=p.getBoundingClientRect(),b=lb.getBoundingClientRect(),W=document.documentElement.clientWidth,w=lm.offsetWidth;
lm.style.right="auto";lm.style.left=Math.max(8,Math.min(b.left+b.width/2-w/2,W-w-8))-o.left-p.clientLeft+"px";lm.style.top=b.bottom-o.top-p.clientTop+6+"px"}
window.addEventListener("resize",place)}
document.addEventListener("click",function(){document.querySelectorAll(".menu").forEach(function(m){m.hidden=true})});
// Hộp ghi chú nổi khi rê chuột vào mốc chú thích [n] hoặc tên chương có lời giới thiệu (data-note) (note-tip.js); chỉ nạp khi trang có những chỗ ấy
if(CS&&CS.src&&document.querySelector("a.fr,[data-note]")){var nt=document.createElement("script");nt.src=CS.src.replace(/tk\.js.*$/,"note-tip.js");document.head.appendChild(nt)}
// Chân mọi trang gộp một hàng "DhammaWare · Bảo mật & Bản quyền · Facebook": gắn từ một chỗ để không phải dựng lại trang kinh. Chỉ là liên kết, không nạp mã của Facebook.
var fn=document.querySelector("footer.foot nav");
if(fn){var HP={en:"en/","zh-hant":"zh-hant/","zh-hans":"zh-hans/",th:"th/",si:"si/",my:"my/",km:"km/",lo:"lo/"};
var lk=function(t,h){var a=document.createElement("a");a.textContent=t;a.href=h;return a};
var home=lk("DhammaWare","https://dhammaware.org/"+(HP[CODE]||""));
// Trang song ngữ: pali.js đổi sang địa chỉ tiếng Anh theo data-en-href
if(fn.querySelector("[data-en-href]"))home.setAttribute("data-en-href","https://dhammaware.org/en/");
var fa=lk("Facebook","https://www.facebook.com/DhammaWare.org/");fa.target="_blank";fa.rel="noopener noreferrer";ready.then(function(){if(N.facebook){fa.title=N.facebook;fa.setAttribute("aria-label",N.facebook)}});
// Dấu chấm đi cùng liên kết đứng trước, để xuống hàng không còn dấu chấm mở đầu dòng
var items=[home].concat([].slice.call(fn.children),[fa]);items.forEach(function(a,i){var sp=document.createElement("span");sp.appendChild(a);if(i<items.length-1){var d=document.createElement("i");d.setAttribute("aria-hidden","true");d.textContent="·";sp.appendChild(d)}fn.appendChild(sp)})}
// Nút (i), kể cả nút do reader.js và tree.js dựng sau: lời giải thích nằm ở phần tử ẩn có id ghi trong aria-controls
if(CS&&CS.src){var it=document.createElement("script");it.src=CS.src.replace(/tk\.js.*$/,"info-tip.js");window.infoTips=[[".ibtn",function(b){return document.getElementById(b.getAttribute("aria-controls"))}]];document.head.appendChild(it)}
// Trang chủ, màn hẹp: danh sách chín tập gập lại; màn rộng thì luôn mở vì không có chỗ bấm
var vol=document.querySelector(".vol"),narrow=window.matchMedia("(max-width:759px)");
if(vol){vol.open=!narrow.matches;narrow.addEventListener("change",function(){vol.open=!narrow.matches})}
// Trang chủ và trang mục lục (.toc, các khung .bk), "ngã tư": viền ô, viền hai khung lớn và vạch chia cột hiện quanh con trỏ chuột. Bỏ qua khi chạm; mỗi khung hình tính một lần.
// Chạy cả khi máy tắt hiệu ứng hoạt hình (prefers-reduced-motion): Tổng Biên tập quyết 23/12/2026, viền mảnh và rất nhẹ máy; khi ấy viền hiện và tắt ngay, không mờ dần.
document.querySelectorAll(".rv,.toc").forEach(function(g){var c=g.classList.contains("toc")?[].slice.call(g.querySelectorAll(".bk")):[].slice.call(g.children).concat([].slice.call(g.querySelectorAll(".trad+.trad"))),at=null;
function paint(){var e=at;at=null;if(!e)return;c.forEach(function(x){var r=x.getBoundingClientRect(),z=r.width/x.offsetWidth||1;x.style.setProperty("--mx",(e.x-r.left)/z+1+"px");x.style.setProperty("--my",(e.y-r.top)/z+1+"px")});g.classList.add("on")}
g.addEventListener("pointermove",function(e){if(e.pointerType!=="mouse")return;if(!at)requestAnimationFrame(paint);at={x:e.clientX,y:e.clientY}});
g.addEventListener("pointerleave",function(){at=null;g.classList.remove("on")});
// iPhone chỉ hiện :active khi có nghe touchstart
g.addEventListener("touchstart",function(){},{passive:true})});
document.addEventListener("keydown",function(e){if(e.key==="Escape"){document.querySelectorAll(".menu").forEach(function(m){m.hidden=true})}});
})();