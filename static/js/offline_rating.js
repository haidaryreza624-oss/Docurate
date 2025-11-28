// offline_rating.js
// Provides queuing of rating POSTs when offline and sync on reconnect.
(function(){
  const QUEUE_KEY = 'docurate_rating_queue_v1';

  function getQueue(){
    try{ return JSON.parse(localStorage.getItem(QUEUE_KEY) || '[]'); }catch(e){ return []; }
  }
  function setQueue(q){ localStorage.setItem(QUEUE_KEY, JSON.stringify(q)); }
  function enqueue(item){ const q=getQueue(); q.push(item); setQueue(q); }
  function dequeueAll(){ const q=getQueue(); setQueue([]); return q; }

  async function sendRating(docId, stars){
    const url = `/document/${docId}/rate/`;
    const form = new URLSearchParams({stars: stars});
    const csrftoken = (function(){
      const name='csrftoken='; const ca=document.cookie.split(';'); for(let c of ca){ c=c.trim(); if(c.indexOf(name)===0) return decodeURIComponent(c.substring(name.length)); } return '';
    })();
    try{
      const resp = await fetch(url, {method:'POST', headers:{'Content-Type':'application/x-www-form-urlencoded','X-Requested-With':'XMLHttpRequest','X-CSRFToken':csrftoken}, body: form});
      if(!resp.ok) throw new Error('Network response not ok');
      return resp.json();
    }catch(err){ throw err; }
  }

  async function syncQueue(){
    if(!navigator.onLine) return;
    const q = getQueue();
    if(!q.length) return;
    // attempt to send items sequentially
    const results = [];
    for(const item of q){
      try{
        const res = await sendRating(item.docId, item.stars);
        results.push({ok:true,res});
      }catch(err){
        results.push({ok:false,err});
        break; // stop on first failure to preserve order
      }
    }
    // Remove successfully sent items
    const failed = results.findIndex(r=>!r.ok);
    if(failed===-1){ setQueue([]); }
    else{ setQueue(q.slice(failed)); }
    // On success, dispatch a custom event so UI can update if needed
    if(results.length && results.every(r=>r.ok)){
      window.dispatchEvent(new CustomEvent('ratingsSynced'));
    }
  }

  // Expose helpers
  window.DocuRateOffline = {
    enqueueRating: function(docId, stars){ enqueue({docId,stars,ts:Date.now()}); },
    syncQueue: syncQueue,
    _sendRating: sendRating
  };

  // Sync when back online
  window.addEventListener('online', function(){ syncQueue(); });

  // Try to sync at load
  window.addEventListener('load', function(){ setTimeout(syncQueue, 2000); });
})();
