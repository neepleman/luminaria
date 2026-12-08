// Converte o guia HTML em PDF com o Chromium do Playwright. Uso: node imprime_pdf.js guia.html saida.pdf
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [ent, sai] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + path.resolve(ent));
  await p.pdf({ path: sai, format: 'A4', landscape: true, printBackground: true, preferCSSPageSize: true });
  await b.close();
})();
