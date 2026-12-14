'use strict';
(() => {
  const catalog = window.MALFOID;
  const comic = id => catalog?.comics?.find(item => item.id === id);
  const projectUrl = id => `comic.html?comic=${encodeURIComponent(id)}`;
  const pageEdition = (id, chapter) => comic(id)?.chapterPageNumberingVersions?.[chapter] ?? comic(id)?.pageNumberingVersion;
  const migratePage = (id, chapter, page, edition) => {
    const current = pageEdition(id, chapter);
    if (!Number.isInteger(page) || page < 0 || !(current >= 2) || Number(edition) === current) return page;
    const entry = comic(id)?.chapters.find(item => item.id === chapter);
    return page > (entry?.pageInsertionAfter ?? -1) ? page + 1 : page;
  };
  const readerUrl = (id, chapter, page = 0, insert = null) => {
    const edition = pageEdition(id, chapter);
    return `reader.html?comic=${encodeURIComponent(id)}&chapter=${encodeURIComponent(chapter)}&page=${page}${edition ? `&edition=${edition}` : ''}${insert ? `&insert=${encodeURIComponent(insert)}` : ''}`;
  };
  const sequences = new WeakMap();
  const readingPages = chapter => {
    if (!sequences.has(chapter)) {
      const inserts = chapter.inserts || [];
      const sequence = chapter.pages.flatMap((page, sourceIndex) => [
        { ...page, sourceIndex },
        ...inserts.filter(insert => insert.afterPage === page.number).map(insert => ({ ...insert, sourceIndex, isInsert: true }))
      ]);
      sequences.set(chapter, sequence);
    }
    return sequences.get(chapter);
  };
  const progress = id => {
    try {
      // The original storage key belongs to Draconia, including still-open old readers.
      const raw = (id === 'draconia' ? localStorage.getItem('malfoid.progress') : null) || localStorage.getItem(`malfoid.progress.${id}`);
      const saved = JSON.parse(raw);
      const selected = comic(id)?.chapters.find(chapter => chapter.id === saved?.chapter);
      if (selected && Number.isInteger(saved.page)) {
        saved.page = migratePage(id, selected.id, saved.page, saved.edition);
        const edition = pageEdition(id, selected.id);
        if (edition) saved.edition = edition;
        if (saved.insert && !selected.inserts?.some(insert => insert.id === saved.insert && insert.afterPage === selected.pages[saved.page]?.number)) delete saved.insert;
      }
      return selected && Number.isInteger(saved.page) && saved.page >= 0 && saved.page < selected.pages.length ? saved : null;
    } catch { return null; }
  };
  window.ReaderLibrary = { catalog, comic, projectUrl, readerUrl, progress, pageEdition, migratePage, readingPages };
})();
