// Run with javascript_tool on the open chat. Read only: scrolls the chat up and notes the
// thumbnail file name of every shared reel/post card, oldest first. Result: window.__cards
window.__cards = window.__cards || [];
const big = () => [...document.querySelectorAll('img')].filter((i) => i.getBoundingClientRect().width > 150);
let box = big()[0];
while (box && !(box.scrollHeight > box.clientHeight + 50 && /auto|scroll/.test(getComputedStyle(box).overflowY))) box = box.parentElement;
const grab = () => {
  const now = big().map((i) => i.src.split('?')[0].split('/').pop());
  for (let k = now.length - 1; k >= 0; k--) {
    if (window.__cards.includes(now[k])) continue;
    const next = now.slice(k + 1).find((n) => window.__cards.includes(n));
    window.__cards.splice(next ? window.__cards.indexOf(next) : window.__cards.length, 0, now[k]);
  }
};
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
grab();
for (let i = 0; box && i < 25 && window.__cards.length < 40; i++) { box.scrollBy(0, -500); await sleep(900); grab(); }
// Output is cut off when long: read it in parts, e.g. window.__cards.slice(-10)
window.__cards.length
