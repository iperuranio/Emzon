// On a phone Emzon cannot run, so the download buttons copy this page's address for the computer instead.
{
  const address = document.querySelector('link[rel=canonical]').href,
    releases = 'https://github.com/iperuranio/Emzon/releases/latest';
  const phone = matchMedia('(pointer: coarse)').matches && !/Windows/.test(navigator.userAgent);
  for (const link of phone ? document.querySelectorAll('[data-get]') : []) {
    const words = link.querySelector('span'),
      short = 'short' in link.dataset,
      rest = short ? 'Copia link' : 'Copia il link per il PC',
      done = short ? 'Copiato' : 'Link copiato',
      failed = short ? 'Apri GitHub' : 'Apri la pagina su GitHub';
    let timer = 0,
      refused = false;
    link.setAttribute('role', 'button');
    words.textContent = rest;
    // The widest label sets the width, so the answer to a tap moves nothing
    document.fonts.ready.then(() => {
      const now = words.textContent;
      const widest = Math.max(
        ...[rest, done, failed].map((text) => {
          words.textContent = text;
          return words.offsetWidth;
        }),
      );
      words.textContent = now;
      Object.assign(words.style, { display: 'inline-block', minWidth: `${Math.ceil(widest)}px`, textAlign: 'center' });
    });
    link.addEventListener('keydown', (event) => {
      if (event.key !== ' ') return;
      event.preventDefault();
      if (!event.repeat) link.click();
    });
    link.addEventListener('click', async (event) => {
      // Where copying is refused, the button becomes the plain link it stands for
      if (refused) return;
      event.preventDefault();
      clearTimeout(timer);
      try {
        await navigator.clipboard.writeText(address);
        words.textContent = done;
        timer = setTimeout(() => {
          words.textContent = rest;
        }, 1800);
      } catch {
        refused = true;
        link.href = releases;
        link.removeAttribute('role');
        words.textContent = failed;
      }
    });
  }
}
