// Shared script for the portfolio pages.
(function(){
  // Muted clips play only while on screen; a viewer's own pause is respected.
  var vids = document.querySelectorAll('video[data-autoplay]');
  vids.forEach(function(v){
    v.addEventListener('pause', function(){
      if (v.dataset.autoPausing) { delete v.dataset.autoPausing; return; }
      if (!v.ended) v.dataset.userPaused = '1';
    });
    v.addEventListener('play', function(){ delete v.dataset.userPaused; });
  });
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function(entries){
      entries.forEach(function(e){
        var v = e.target;
        if (e.isIntersecting) { if (!v.dataset.userPaused) v.play().catch(function(){}); }
        else if (!v.paused) { v.dataset.autoPausing = '1'; v.pause(); }
      });
    }, {threshold: 0.35});
    vids.forEach(function(v){ io.observe(v); });
  } else {
    vids.forEach(function(v){ v.play().catch(function(){}); });
  }

  // 360-degree CAD renders: open the 4K viewer full screen in place (Esc or Close to exit).
  document.querySelectorAll('a.render').forEach(function(a){
    a.addEventListener('click', function(ev){
      ev.preventDefault();
      var ov = document.createElement('div');
      ov.className = 'viewer';
      ov.innerHTML = '<button type="button">Close ✕</button><iframe allowfullscreen title="360-degree render: drag to rotate, scroll to zoom"></iframe>';
      ov.querySelector('iframe').src = a.getAttribute('href');
      function close(){ ov.remove(); document.body.style.overflow=''; document.removeEventListener('keydown', onKey); a.focus(); }
      function onKey(e){ if (e.key === 'Escape') close(); }
      ov.querySelector('button').addEventListener('click', close);
      document.addEventListener('keydown', onKey);
      document.body.appendChild(ov);
      document.body.style.overflow = 'hidden';
      ov.querySelector('button').focus();
    });
  });
})();
