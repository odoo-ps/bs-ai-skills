// Copy the answer as rich text (HTML with its images) and plain text, ready to paste in an Odoo ticket.
document.querySelector('.copy').addEventListener('click', (ev) => {
  const btn = ev.currentTarget, el = document.getElementById('answer'), label = btn.textContent;
  const done = () => { btn.textContent = btn.dataset.copied; setTimeout(() => { btn.textContent = label; }, 2000); };
  const bySelection = () => {
    const range = document.createRange(); range.selectNodeContents(el);
    const sel = getSelection(); sel.removeAllRanges(); sel.addRange(range);
    document.execCommand('copy'); sel.removeAllRanges(); done();
  };
  if (window.ClipboardItem && navigator.clipboard && navigator.clipboard.write) {
    navigator.clipboard.write([new ClipboardItem({
      'text/html': new Blob([el.innerHTML], {type: 'text/html'}),
      'text/plain': new Blob([el.innerText], {type: 'text/plain'}),
    })]).then(done, bySelection);
  } else {
    bySelection();
  }
});
