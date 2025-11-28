(function(){
  const sortForm = document.getElementById('sort-form');
  if(!sortForm) return;
  const sortBy = document.getElementById('sort-by');
  const order = document.getElementById('order');

  function applyFilters(){
    const params = new URLSearchParams(window.location.search);
    if(sortBy && sortBy.value) params.set('sort_by', sortBy.value); else params.delete('sort_by');
    if(order && order.value) params.set('order', order.value); else params.delete('order');
    // reset page when changing filters
    params.delete('page');
    const newUrl = window.location.pathname + '?' + params.toString();
    window.location.href = newUrl;
  }

  sortBy.addEventListener('change', applyFilters);
  order.addEventListener('change', applyFilters);
})();
