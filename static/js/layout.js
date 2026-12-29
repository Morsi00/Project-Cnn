// Shared sidebar + header. Edit here once and every page updates.
(function () {
  const page = document.body.dataset.page;
  const links = [
    ['dashboard', '/dashboard', 'dashboard', 'Dashboard'],
    ['new', '/new', 'document_scanner', 'New Inspection'],
    ['history', '/history', 'history', 'Inspection History'],
    ['analytics', '/analytics', 'analytics', 'Analytics'],
    ['settings', '/settings', 'settings', 'Settings']
  ];

  const nav = links.map(([id, href, icon, text]) => {
    const active = id === page;
    const cls = active
      ? 'text-primary font-semibold border-l-2 border-primary bg-surface-container-high/50'
      : 'text-on-surface-variant hover:text-on-surface';
    return `<a href="${href}" ${active ? 'aria-current="page"' : ''} class="flex items-center gap-space-sm px-space-sm py-2.5 rounded-lg font-label-lg text-label-lg hover:bg-surface-container-high transition-all duration-200 ${cls}">
      <span class="material-symbols-outlined text-[20px]" ${active ? `style="font-variation-settings: 'FILL' 1;"` : ''}>${icon}</span><span>${text}</span></a>`;
  }).join('');

  document.getElementById('sidebar').outerHTML = `
  <div id="overlay" class="hidden fixed inset-0 bg-black/60 z-40 lg:hidden"></div>
  <aside id="sidebar" class="hidden lg:flex fixed lg:sticky top-0 left-0 z-50 flex-col justify-between h-screen w-64 shrink-0 px-space-md py-space-lg bg-surface-container-low border-r border-outline-variant overflow-y-auto">
    <div class="flex flex-col gap-space-lg">
      <div class="flex items-center gap-space-sm px-space-sm">
        <div class="w-9 h-9 rounded-lg bg-primary-container/20 border border-primary/40 flex items-center justify-center text-primary shrink-0"><span class="material-symbols-outlined">shield</span></div>
        <div class="flex flex-col">
          <span class="font-headline-md text-headline-md tracking-tight">BagGuard AI</span>
          <span class="font-body-sm text-body-sm text-on-surface-variant">Intelligent X-Ray Inspection</span>
        </div>
      </div>
      <nav aria-label="Main Navigation" class="flex flex-col gap-1">${nav}</nav>
    </div>
    <div class="flex flex-col gap-space-sm pt-space-md border-t border-outline-variant/60">
      <div class="flex items-center gap-space-sm px-space-sm py-2 rounded-lg bg-surface-container text-tertiary">
        <span class="material-symbols-outlined text-[18px]">check_circle</span><span class="font-label-md text-label-md">AI System Online</span>
      </div>
      <div class="flex items-center gap-space-sm px-space-sm py-2 text-on-surface-variant">
        <span class="material-symbols-outlined text-[20px]">account_circle</span><span class="font-body-sm text-body-sm">Security Operator - Inspection Officer</span>
      </div>
    </div>
  </aside>`;

  document.getElementById('header').outerHTML = `
  <header class="flex justify-between items-center w-full px-space-lg py-space-md bg-surface border-b border-outline-variant sticky top-0 z-30">
    <div class="flex items-center gap-space-sm">
      <button id="menu-btn" aria-label="Open navigation" type="button" class="lg:hidden p-2 rounded-lg text-on-surface-variant hover:bg-surface-container-high"><span class="material-symbols-outlined">menu</span></button>
      <span class="font-headline-lg text-headline-lg font-bold tracking-tight">BagGuard AI</span>
      <span class="hidden sm:inline-flex items-center px-2.5 py-0.5 rounded-full font-label-sm text-label-sm bg-surface-container-high text-on-surface-variant border border-outline-variant ml-2">Checkpoint Alpha • Lane 04</span>
    </div>
    <div class="flex items-center gap-space-sm">
      <button aria-label="Notifications" type="button" class="relative p-2 rounded-lg text-on-surface-variant hover:bg-surface-container-high"><span class="material-symbols-outlined">notifications</span><span class="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-error"></span></button>
      <div class="w-8 h-8 rounded-full bg-surface-container-high border border-outline-variant flex items-center justify-center"><span class="material-symbols-outlined text-primary text-[20px]">person</span></div>
    </div>
  </header>`;

  const side = document.getElementById('sidebar');
  const overlay = document.getElementById('overlay');
  function toggle() {
    side.classList.toggle('hidden');
    side.classList.toggle('flex');
    overlay.classList.toggle('hidden');
  }
  document.getElementById('menu-btn').addEventListener('click', toggle);
  overlay.addEventListener('click', toggle);
})();
