(function(){
  const input = document.getElementById('search-input');
  const suggestions = document.getElementById('search-suggestions');
  if(!input || !suggestions) return;

  let timer = null;
  function hide() { suggestions.style.display = 'none'; suggestions.innerHTML = ''; }
  function show() { suggestions.style.display = 'block'; }

  function renderResults(items){
    suggestions.innerHTML = '';
    if(!items || !items.length){
      const el = document.createElement('div'); el.className='list-group-item list-group-item-action text-muted'; el.textContent='No results'; suggestions.appendChild(el); show(); return;
    }
    items.forEach(it=>{
      const a = document.createElement('a');
      a.className='list-group-item list-group-item-action d-flex align-items-center';
      a.href = '/document/'+it.id+'/' ;
      a.innerHTML = `<div style="width:48px;height:48px;flex:0 0 48px;margin-right:8px;"><img src="${it.cover}" style="width:100%;height:100%;object-fit:cover;" alt=""></div><div><div style="font-weight:600">${it.title}</div><div style="font-size:0.9rem;color:#6c757d">Avg: ${parseFloat(it.avg).toFixed(1)}</div></div>`;
      suggestions.appendChild(a);
    });
    show();
  }

  async function query(q){
    if(!q) { hide(); return; }
    if(!navigator.onLine){ renderResults([]); return; }
    try{
      const resp = await fetch('/search/?q='+encodeURIComponent(q));
      if(!resp.ok) throw new Error('Network error');
      const data = await resp.json();
      renderResults(data.results);
    }catch(err){ renderResults([]); }
  }

  input.addEventListener('input', function(e){
    const v = this.value.trim();
    clearTimeout(timer);
    timer = setTimeout(()=>query(v), 250);
  });

  // hide suggestions when clicking outside
  document.addEventListener('click', function(e){ if(!suggestions.contains(e.target) && e.target !== input) hide(); });

  // position suggestions
  function position(){ const rect = input.getBoundingClientRect(); suggestions.style.left = (rect.left)+'px'; suggestions.style.top = (rect.bottom + window.scrollY)+'px'; suggestions.style.width = Math.max(320, rect.width)+'px'; }
  window.addEventListener('resize', position); window.addEventListener('scroll', position); input.addEventListener('focus', position);
})();
