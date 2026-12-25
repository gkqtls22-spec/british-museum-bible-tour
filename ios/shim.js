// 아이폰(Scriptable) 연결부: 요청을 모아 두었다가 Scriptable이 0.3초마다 가져가 처리함
(function(){
  var q = [];
  function push(x){ q.push(x); }
  window.__drain = function(){ return JSON.stringify(q.splice(0)); };

  // localStorage를 못 쓰면 메모리로 대신함. 어느 쪽이든 관람 기록은 Scriptable 파일에도 저장한다.
  var lsOk = false;
  try { localStorage.setItem("__t", "1"); localStorage.removeItem("__t"); lsOk = true; } catch (e) {}
  if (!lsOk){
    function Mem(){}
    Mem.prototype.getItem = function(k){ return Object.prototype.hasOwnProperty.call(this, k) ? this[k] : null; };
    Mem.prototype.setItem = function(k, v){ this[k] = String(v); persist(); };
    Mem.prototype.removeItem = function(k){ delete this[k]; persist(); };
    Mem.prototype.key = function(i){ return Object.keys(this)[i] || null; };
    Object.defineProperty(Mem.prototype, "length", { get: function(){ return Object.keys(this).length; } });
    try { Object.defineProperty(window, "localStorage", { value: new Mem(), configurable: true }); } catch (e) {}
  }
  // 지난번 기록 불러오기
  try {
    var saved = window.__SAVED__ || {};
    Object.keys(saved).forEach(function(k){ localStorage.setItem(k, saved[k]); });
  } catch (e) {}
  var t = null;
  function persist(){
    clearTimeout(t);
    t = setTimeout(function(){
      var o = {};
      try { for (var i = 0; i < localStorage.length; i++){ var k = localStorage.key(i); if (/^bm-bible-tour:/.test(k)) o[k] = localStorage.getItem(k); } } catch (e) {}
      push({ t: "store", data: JSON.stringify(o) });
    }, 300);
  }
  if (lsOk){
    var S = Storage.prototype, set = S.setItem, rem = S.removeItem;
    S.setItem = function(k, v){ set.call(this, k, v); persist(); };
    S.removeItem = function(k){ rem.call(this, k); persist(); };
  }
  // 바깥 링크(BibleGateway 등)는 사파리로
  document.addEventListener("click", function(e){
    var a = e.target.closest && e.target.closest("a[href^='http']");
    if (a){ e.preventDefault(); push({ t: "open", url: a.href }); }
  }, true);
})();
