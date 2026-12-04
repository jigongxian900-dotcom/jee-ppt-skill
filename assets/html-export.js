/* Slide Master export from the current browser state. Dependencies are bundled by enable_html_export.py. */
(() => {
  'use strict';
  const deck = document.getElementById('deck');
  const pptxButton = document.querySelector('[data-sm-export="pptx"]');
  const pdfButton = document.querySelector('[data-sm-export="pdf"]');
  const status = document.querySelector('[data-sm-export-status]');
  const state = message => { if (status) status.textContent = message; };
  pdfButton?.addEventListener('click', () => window.print());
  pptxButton?.addEventListener('click', async () => {
    const width = Number(deck?.dataset.smCanvasWidth);
    const height = Number(deck?.dataset.smCanvasHeight);
    const pages = Array.from(deck?.querySelectorAll(':scope > section.slide') || []);
    if (!width || !height || !pages.length) {
      state('缺少演示画布或页面');
      return;
    }
    pptxButton.disabled = true;
    state('正在导出当前稿件');
    document.documentElement.classList.add('exporting');
    document.dispatchEvent(new CustomEvent('sm:before-pptx'));
    try {
      await document.fonts.ready;
      const pptx = new PptxGenJS();
      const slideWidth = width / 120;
      const slideHeight = height / 120;
      pptx.defineLayout({ name: 'CURRENT_CANVAS', width: slideWidth, height: slideHeight });
      pptx.layout = 'CURRENT_CANVAS';
      for (const page of pages) {
        const png = await htmlToImage.toPng(page, {
          width, height, pixelRatio: 1.5, skipFonts: true,
          style: { zoom: '1', transform: 'none', visibility: 'visible', opacity: '1' },
          filter: child => !(child instanceof Element && child.hasAttribute('data-sm-editor-chrome'))
        });
        const slide = pptx.addSlide();
        slide.addImage({ data: png, x: 0, y: 0, w: slideWidth, h: slideHeight });
        slide.addNotes('此页为静态图片。可编辑稿为 HTML。');
      }
      await pptx.writeFile({ fileName: document.title + '_图片版.pptx' });
      state('静态 PPTX 已生成');
    } catch (error) {
      state('导出失败，请查看报错');
      console.error(error);
    } finally {
      document.documentElement.classList.remove('exporting');
      document.dispatchEvent(new CustomEvent('sm:after-pptx'));
      pptxButton.disabled = false;
    }
  });
})();
