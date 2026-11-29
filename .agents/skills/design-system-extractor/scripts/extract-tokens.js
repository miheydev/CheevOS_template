// Design System Token Extractor v2
// Выполняется в контексте браузера через Playwright page.evaluate()
// Возвращает JSON с извлечёнными токенами

(() => {
  const result = {
    meta: {
      url: location.href,
      title: document.title,
      timestamp: new Date().toISOString(),
      themeColor: null,
      ogImage: null,
      generator: null,
    },
    cssVariables: {},
    colors: { text: [], background: [], border: [], svg: [] },
    typography: { families: [], fontLinks: [], scale: [], weights: [] },
    spacing: [],
    effects: { shadows: [], radii: [], transitions: [], animations: [] },
    layout: { maxWidths: [], breakpoints: [] },
    components: { buttons: [], cards: [], inputs: [] },
  };

  // ====== Helper: rgba/rgb to hex ======
  function rgbToHex(rgb) {
    if (!rgb || rgb === 'transparent' || rgb === 'rgba(0, 0, 0, 0)') return null;
    const match = rgb.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/);
    if (!match) return rgb;
    const [, r, g, b] = match;
    return '#' + [r, g, b].map(x => parseInt(x).toString(16).padStart(2, '0')).join('');
  }

  // ====== 0. Meta tags ======
  const themeColor = document.querySelector('meta[name="theme-color"]');
  if (themeColor) result.meta.themeColor = themeColor.content;

  const ogImage = document.querySelector('meta[property="og:image"]');
  if (ogImage) result.meta.ogImage = ogImage.content;

  const generator = document.querySelector('meta[name="generator"]');
  if (generator) result.meta.generator = generator.content;

  // ====== 1. CSS Custom Properties + breakpoints + animations ======
  const animationNames = new Set();

  for (const sheet of document.styleSheets) {
    try {
      const processRules = (rules) => {
        for (const rule of rules) {
          // :root variables
          if (rule.selectorText === ':root' || rule.selectorText === ':root, :host' ||
              rule.selectorText === ':root, :host, .sl-theme-light') {
            for (const prop of rule.style) {
              if (prop.startsWith('--')) {
                result.cssVariables[prop] = rule.style.getPropertyValue(prop).trim();
              }
            }
          }
          // Media queries → breakpoints
          if (rule instanceof CSSMediaRule) {
            const match = rule.conditionText?.match(/\(min-width:\s*([\d.]+(?:px|em|rem))\)/);
            if (match) result.layout.breakpoints.push(match[1]);
            // Recurse into media rules
            processRules(rule.cssRules || []);
          }
          // Keyframes → animations
          if (rule instanceof CSSKeyframesRule) {
            animationNames.add(rule.name);
          }
        }
      };
      processRules(sheet.cssRules || []);
    } catch (e) {
      // Cross-origin stylesheet — skip
    }
  }
  result.effects.animations = [...animationNames];

  // ====== 2. SVG colors ======
  const svgColorSet = new Set();
  document.querySelectorAll('svg [fill], svg [stroke]').forEach(el => {
    const fill = el.getAttribute('fill');
    const stroke = el.getAttribute('stroke');
    if (fill && fill !== 'none' && fill !== 'currentColor' && !fill.startsWith('url')) {
      svgColorSet.add(fill.startsWith('#') ? fill : rgbToHex(fill));
    }
    if (stroke && stroke !== 'none' && stroke !== 'currentColor' && !stroke.startsWith('url')) {
      svgColorSet.add(stroke.startsWith('#') ? stroke : rgbToHex(stroke));
    }
  });
  // Also check computed styles on SVGs
  document.querySelectorAll('svg').forEach(svg => {
    const cs = getComputedStyle(svg);
    const fill = rgbToHex(cs.fill);
    const stroke = rgbToHex(cs.stroke);
    if (fill) svgColorSet.add(fill);
    if (stroke) svgColorSet.add(stroke);
  });

  // ====== 3. Computed styles from all visible elements ======
  const allElements = document.querySelectorAll('body *');
  const colorSet = new Set();
  const bgColorSet = new Set();
  const borderColorSet = new Set();
  const fontSizeMap = new Map();
  const fontFamilySet = new Set();
  const weightSet = new Set();
  const spacingSet = new Set();
  const shadowSet = new Set();
  const radiusSet = new Set();
  const transitionSet = new Set();
  const maxWidthSet = new Set();

  // No cap — iterate all elements for accuracy
  for (const el of allElements) {
    // Skip truly hidden elements (display:none), but include fixed/absolute elements
    const cs = getComputedStyle(el);
    if (cs.display === 'none') continue;

    // Colors
    const color = rgbToHex(cs.color);
    const bgColor = rgbToHex(cs.backgroundColor);
    if (color) colorSet.add(color);
    if (bgColor) bgColorSet.add(bgColor);

    // Border colors (only if border is visible)
    if (cs.borderWidth !== '0px' && cs.borderStyle !== 'none') {
      const bc = rgbToHex(cs.borderTopColor);
      if (bc) borderColorSet.add(bc);
    }

    // Typography
    const fontSize = cs.fontSize;
    const fontFamily = cs.fontFamily;
    const fontWeight = cs.fontWeight;
    if (fontSize) fontSizeMap.set(fontSize, (fontSizeMap.get(fontSize) || 0) + 1);
    if (fontFamily) {
      const primary = fontFamily.split(',')[0].trim().replace(/['"]/g, '');
      if (primary && !['serif', 'sans-serif', 'monospace', 'cursive', 'fantasy', 'system-ui'].includes(primary)) {
        fontFamilySet.add(primary);
      }
    }
    if (fontWeight) weightSet.add(fontWeight);

    // Spacing
    for (const prop of ['paddingTop', 'paddingRight', 'paddingBottom', 'paddingLeft',
                         'marginTop', 'marginRight', 'marginBottom', 'marginLeft',
                         'gap', 'rowGap', 'columnGap']) {
      const val = cs[prop];
      if (val && val !== '0px' && val !== 'auto' && val !== 'normal' && !val.includes('-')) {
        spacingSet.add(val);
      }
    }

    // Effects
    if (cs.boxShadow !== 'none') shadowSet.add(cs.boxShadow);
    if (cs.borderRadius !== '0px') radiusSet.add(cs.borderRadius);
    if (cs.transition && cs.transition !== 'all 0s ease 0s' && cs.transition !== 'none 0s ease 0s') {
      transitionSet.add(cs.transition);
    }

    // Layout
    if (cs.maxWidth !== 'none' && cs.maxWidth !== '0px') {
      maxWidthSet.add(cs.maxWidth);
    }

    // ====== Pseudo-elements ::before / ::after ======
    for (const pseudo of ['::before', '::after']) {
      const pcs = getComputedStyle(el, pseudo);
      if (pcs.content && pcs.content !== 'none' && pcs.content !== 'normal' && pcs.content !== '""') {
        const pBg = rgbToHex(pcs.backgroundColor);
        const pColor = rgbToHex(pcs.color);
        if (pBg) bgColorSet.add(pBg);
        if (pColor) colorSet.add(pColor);
      }
    }
  }

  // ====== 4. Components ======

  // Buttons
  const buttons = document.querySelectorAll('button, a[class*="btn"], a[class*="button"], a[class*="Btn"], [role="button"], input[type="submit"]');
  const seenButtonStyles = new Set();
  for (const btn of buttons) {
    const cs = getComputedStyle(btn);
    if (cs.display === 'none' || cs.visibility === 'hidden') continue;
    const key = `${cs.backgroundColor}|${cs.color}|${cs.borderRadius}|${cs.fontSize}`;
    if (seenButtonStyles.has(key)) continue;
    seenButtonStyles.add(key);
    result.components.buttons.push({
      text: btn.textContent?.trim().substring(0, 50) || '',
      background: rgbToHex(cs.backgroundColor),
      color: rgbToHex(cs.color),
      border: cs.border,
      borderRadius: cs.borderRadius,
      padding: cs.padding,
      fontSize: cs.fontSize,
      fontWeight: cs.fontWeight,
      fontFamily: cs.fontFamily?.split(',')[0].trim().replace(/['"]/g, ''),
      boxShadow: cs.boxShadow !== 'none' ? cs.boxShadow : null,
      transition: cs.transition !== 'all 0s ease 0s' ? cs.transition : null,
    });
  }

  // Cards
  const cardCandidates = document.querySelectorAll('[class*="card"], [class*="Card"], article, [class*="tile"], [class*="Tile"]');
  const seenCardStyles = new Set();
  for (const card of cardCandidates) {
    const cs = getComputedStyle(card);
    if (cs.display === 'none') continue;
    const key = `${cs.boxShadow}|${cs.borderRadius}|${cs.backgroundColor}`;
    if (seenCardStyles.has(key)) continue;
    seenCardStyles.add(key);
    result.components.cards.push({
      boxShadow: cs.boxShadow !== 'none' ? cs.boxShadow : null,
      borderRadius: cs.borderRadius,
      padding: cs.padding,
      background: rgbToHex(cs.backgroundColor),
      border: cs.border,
    });
  }

  // Inputs
  const inputs = document.querySelectorAll('input:not([type="hidden"]):not([type="submit"]):not([type="button"]), textarea, select');
  const seenInputStyles = new Set();
  for (const input of inputs) {
    const cs = getComputedStyle(input);
    if (cs.display === 'none') continue;
    const key = `${cs.border}|${cs.borderRadius}|${cs.padding}`;
    if (seenInputStyles.has(key)) continue;
    seenInputStyles.add(key);
    result.components.inputs.push({
      border: cs.border,
      borderRadius: cs.borderRadius,
      padding: cs.padding,
      fontSize: cs.fontSize,
      background: rgbToHex(cs.backgroundColor),
      color: rgbToHex(cs.color),
    });
  }

  // ====== 5. Font links ======
  const fontLinks = new Set();
  document.querySelectorAll('link[href*="fonts.googleapis"], link[href*="fonts.gstatic"], link[href*="fonts.bunny"]').forEach(link => {
    fontLinks.add(link.href);
  });
  document.querySelectorAll('style').forEach(style => {
    const imports = style.textContent?.match(/@import\s+url\(['"]?([^'")\s]+fonts[^'")\s]*)['"]?\)/g);
    if (imports) imports.forEach(i => fontLinks.add(i));
  });

  // ====== Assemble final result ======
  result.colors.text = [...colorSet].filter(Boolean).sort();
  result.colors.background = [...bgColorSet].filter(Boolean).sort();
  result.colors.border = [...borderColorSet].filter(Boolean).sort();
  result.colors.svg = [...svgColorSet].filter(Boolean).sort();

  result.typography.families = [...fontFamilySet].sort();
  result.typography.fontLinks = [...fontLinks];
  result.typography.scale = [...fontSizeMap.entries()]
    .sort((a, b) => parseFloat(a[0]) - parseFloat(b[0]))
    .map(([size, count]) => ({ size, count }));
  result.typography.weights = [...weightSet].sort((a, b) => parseInt(a) - parseInt(b));

  result.spacing = [...spacingSet].sort((a, b) => parseFloat(a) - parseFloat(b));

  result.effects.shadows = [...shadowSet];
  result.effects.radii = [...radiusSet].sort((a, b) => parseFloat(a) - parseFloat(b));
  result.effects.transitions = [...transitionSet].slice(0, 15);

  result.layout.maxWidths = [...maxWidthSet].sort((a, b) => parseFloat(a) - parseFloat(b));
  result.layout.breakpoints = [...new Set(result.layout.breakpoints)].sort((a, b) => parseFloat(a) - parseFloat(b));

  return result;
})();
