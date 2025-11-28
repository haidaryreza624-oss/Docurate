class SimpleMasonry {
  constructor(containerSelector, itemSelector, columnWidth = 260, gap = 12) {
    this.container = document.querySelector(containerSelector);
    this.itemSelector = itemSelector;
    this.columnWidth = columnWidth;
    this.gap = gap;
    this.columns = [];
    if (!this.container) return;
    this.container.style.boxSizing = 'border-box';
    this.container.style.width = '100%';
    this.container.style.display = 'flex';
    this.container.style.alignItems = 'flex-start';
    this.container.style.gap = this.gap + 'px';
    this.items = Array.from(this.container.querySelectorAll(this.itemSelector));
    this._boundResize = this.relayout.bind(this);
    this._init();
  }

  _init() {
    // wait for images inside the container to be loaded
    this._imagesLoaded(this.container, () => {
      this.relayout();
      window.addEventListener('resize', this._debounce(this._boundResize, 120));
    });
  }

  _imagesLoaded(container, cb) {
    const imgs = Array.from(container.querySelectorAll('img'));
    if (imgs.length === 0) return cb();
    let loaded = 0; const total = imgs.length;
    imgs.forEach(img => {
      if (img.complete && img.naturalHeight !== 0) {
        loaded++; if (loaded === total) cb();
        return;
      }
      img.addEventListener('load', () => { loaded++; if (loaded === total) cb(); });
      img.addEventListener('error', () => { loaded++; if (loaded === total) cb(); });
    });
  }

  _debounce(fn, wait) { let t = null; return function(...args){ clearTimeout(t); t = setTimeout(()=>fn.apply(this, args), wait); }.bind(this); }

  relayout() {
    // clear previous columns
    this._clearCols();
    // measure and decide columns
    const containerWidth = this.container.clientWidth;
    let cols = Math.max(1, Math.floor(containerWidth / this.columnWidth));
    // limit columns to reasonable max (12)
    cols = Math.min(cols, 12);
    // create column elements
    for (let i = 0; i < cols; i++) {
      const col = document.createElement('div');
      col.className = 'masonry-col';
      col.style.display = 'flex';
      col.style.flexDirection = 'column';
      col.style.gap = this.gap + 'px';
      col.style.flex = '1 1 0';
      this.container.appendChild(col);
      this.columns.push(col);
    }

    // place items into shortest column
    this.items.forEach(item => {
      // ensure item is removed from DOM if it existed
      if (item.parentElement && item.parentElement !== this.container) {
        // nothing
      }
      // find shortest column by offsetHeight
      let target = this.columns[0]; let minH = target.offsetHeight;
      for (let c of this.columns) { if (c.offsetHeight < minH) { minH = c.offsetHeight; target = c; } }
      target.appendChild(item);
    });
  }

  _clearCols() {
    // Move items back to container to reset
    if (this.columns.length) {
      const allItems = [];
      this.columns.forEach(c => { Array.from(c.children).forEach(it => allItems.push(it)); c.remove(); });
      // clear container content
      this.container.innerHTML = '';
      // re-attach items to container as direct children (they will be redistributed)
      allItems.forEach(it => this.container.appendChild(it));
    }
    // ensure items list is up to date
    this.items = Array.from(this.container.querySelectorAll(this.itemSelector));
    this.columns = [];
  }
}

// expose SimpleMasonry globally for easy init
window.SimpleMasonry = SimpleMasonry;
