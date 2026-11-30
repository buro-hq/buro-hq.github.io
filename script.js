document.documentElement.classList.add('js');

const menuButton = document.querySelector('.nav-toggle');
const siteNav = document.getElementById('site-nav');
function closeMenu(returnFocus = false) {
  if (!menuButton || !siteNav) return;
  siteNav.classList.remove('is-open');
  menuButton.setAttribute('aria-expanded', 'false');
  if (returnFocus) menuButton.focus();
}
if (menuButton && siteNav) {
  menuButton.addEventListener('click', () => {
    const open = menuButton.getAttribute('aria-expanded') !== 'true';
    menuButton.setAttribute('aria-expanded', String(open));
    siteNav.classList.toggle('is-open', open);
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && menuButton.getAttribute('aria-expanded') === 'true')
      closeMenu(true);
  });
  siteNav.addEventListener('click', (event) => {
    if (event.target.closest('a')) closeMenu();
  });
  matchMedia('(min-width: 801px)').addEventListener('change', (event) => {
    if (event.matches) closeMenu();
  });
}

const tabs = [...document.querySelectorAll('[role="tab"]')];
function selectTab(tab) {
  for (const item of tabs) {
    const selected = item === tab;
    item.setAttribute('aria-selected', String(selected));
    item.tabIndex = selected ? 0 : -1;
    document.getElementById(item.getAttribute('aria-controls')).hidden = !selected;
  }
}
for (const [index, tab] of tabs.entries()) {
  tab.addEventListener('click', () => selectTab(tab));
  tab.addEventListener('keydown', (event) => {
    let next;
    if (event.key === 'ArrowRight') next = (index + 1) % tabs.length;
    if (event.key === 'ArrowLeft') next = (index - 1 + tabs.length) % tabs.length;
    if (event.key === 'Home') next = 0;
    if (event.key === 'End') next = tabs.length - 1;
    if (next === undefined) return;
    event.preventDefault();
    selectTab(tabs[next]);
    tabs[next].focus();
  });
}

for (const button of document.querySelectorAll('[data-copy-target], #copy-install')) {
  button.addEventListener('click', async () => {
    const target = document.getElementById(button.dataset.copyTarget || 'install-commands');
    if (!target) return;
    const status =
      button.closest('.code-block')?.querySelector('[role="status"]') ||
      document.getElementById('copy-status');
    const original = button.textContent;
    try {
      await navigator.clipboard.writeText(target.textContent);
      button.textContent = 'Copied';
      if (status) status.textContent = 'Copied to clipboard.';
      setTimeout(() => {
        button.textContent = original;
      }, 2500);
    } catch {
      const range = document.createRange();
      range.selectNodeContents(target);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      if (status) status.textContent = 'Text selected. Use your keyboard to copy.';
    }
  });
}

const explorer = document.querySelector('[data-bench-explorer]');
if (explorer) {
  const observations = [...explorer.querySelectorAll('.benchmark-observation')];
  const controls = [...explorer.querySelectorAll('[data-filter]')];
  const followup = explorer.querySelector('[data-followup]');
  let timing = 'total';
  function update() {
    const filters = Object.fromEntries(
      controls.map((control) => [control.dataset.filter, control.value]),
    );
    for (const row of observations) {
      row.hidden =
        Object.entries(filters).some(
          ([key, value]) => value !== 'all' && row.dataset[key] !== value,
        ) ||
        (!followup.checked && row.dataset.phase === 'followup');
      const seconds = Number(row.dataset[timing]);
      row
        .querySelector('.time-value')
        ?.replaceChildren(document.createTextNode(seconds.toFixed(1) + 's'));
      const bar = row.querySelector('.bar-fill');
      if (bar) bar.style.width = (seconds / Number(explorer.dataset.chartMax)) * 100 + '%';
    }
    for (const group of explorer.querySelectorAll('.chart-group')) {
      group.hidden = !group.querySelector('.chart-row:not([hidden])');
    }
    const visible = [...explorer.querySelectorAll('tbody tr:not([hidden])')];
    const accepted = visible.filter((row) => row.dataset.accepted === 'true').length;
    explorer.querySelector('[data-empty-results]').hidden = visible.length !== 0;
    explorer.querySelector('.bar-chart').hidden = visible.length === 0;
    explorer.querySelector('.results-table').closest('.table-scroll').hidden = visible.length === 0;
    explorer.querySelector('[data-filter-status]').textContent =
      visible.length + ' recorded runs · ' + accepted + ' passed the code and check requirements.';
    explorer.querySelector('[data-time-heading]').textContent =
      timing === 'total' ? 'Including host checks' : 'Buro run only';
    explorer.querySelector('[data-time-caption]').textContent =
      timing === 'total'
        ? 'Includes setup and the independent checks run afterward. Human review time was not measured.'
        : 'Buro run only. Excludes our later checks and human review.';
    for (const button of explorer.querySelectorAll('[data-time]'))
      button.setAttribute('aria-pressed', String(button.dataset.time === timing));
  }
  for (const control of [...controls, followup]) control.addEventListener('change', update);
  for (const button of explorer.querySelectorAll('[data-time]')) {
    button.addEventListener('click', () => {
      timing = button.dataset.time;
      update();
    });
  }
  update();
}
