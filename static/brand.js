/* Runtime brand adapter: public identity is configuration-driven. */
(async function loadBrandIdentity() {
  try {
    const response = await fetch('/api/brand', { headers: { 'Accept': 'application/json' } });
    if (!response.ok) return;
    const config = await response.json();
    const brand = config && config.brand;
    if (!brand || !brand.name) return;

    const legacy = brand.legacy_name || 'VedicConnect';
    const replaceText = (root) => {
      const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
      const nodes = [];
      while (walker.nextNode()) nodes.push(walker.currentNode);
      for (const node of nodes) {
        if (node.nodeValue && node.nodeValue.includes(legacy)) {
          node.nodeValue = node.nodeValue.split(legacy).join(brand.name);
        }
      }
    };
    replaceText(document.body);
    const title = document.title || '';
    document.title = title.includes(legacy) ? title.split(legacy).join(brand.name) : brand.name + ' · ' + title;

    const meta = document.querySelector('meta[name="description"]');
    if (meta && brand.description) meta.setAttribute('content', brand.description);

    const observer = new MutationObserver((records) => {
      for (const record of records) {
        for (const node of record.addedNodes) {
          if (node.nodeType === Node.TEXT_NODE && node.nodeValue && node.nodeValue.includes(legacy)) {
            node.nodeValue = node.nodeValue.split(legacy).join(brand.name);
          } else if (node.nodeType === Node.ELEMENT_NODE) {
            replaceText(node);
          }
        }
      }
    });
    observer.observe(document.body, { childList: true, subtree: true });
  } catch (error) {
    // Brand adapter is non-blocking; the static pilot UI remains usable if config is unavailable.
    console.warn('Brand configuration could not be loaded.', error);
  }
})();
/* Load the first-visit accessibility guide after the page markup is available. */
const guideScript = document.createElement('script');
guideScript.src = '/static/guide.js';
guideScript.defer = true;
document.head.append(guideScript);
