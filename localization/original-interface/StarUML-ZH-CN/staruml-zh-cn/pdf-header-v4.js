'use strict'

// StarUML 4.1.6 writes PDF titles with a Latin-only font. Use its existing
// Unicode canvas for that one call; keep the vendor exporter and watermarks.
exports.install = function (app) {
  if (String(app.version) !== '4.1.6') return false
  const path = require('path')
  const root = app.getAppPath()
  const exporter = require(path.join(root, 'src/engine/diagram-export'))
  if (exporter.exportToPDF.starumlChineseHeaderFix) return true
  const PDFDocument = require(path.join(root, 'node_modules/pdfkit'))
  const PDFCanvas = require(path.join(root, 'src/engine/pdf-graphics')).PDFCanvas
  const originalExport = exporter.exportToPDF
  function exportWithUnicodeTitle (diagrams, filename, options) {
    if (!options || !options.showName) return originalExport.apply(this, arguments)
    const titles = new Set(diagrams.map(d => d.getPathname()))
    const originalText = PDFDocument.prototype.text
    let writingTitle = false
    PDFDocument.prototype.text = function (text, x, y) {
      if (!writingTitle && arguments.length === 3 && x === 30 && y === 20 &&
          typeof text === 'string' && /[^\x00-\x7f]/.test(text) && titles.has(text)) {
        writingTitle = true
        try {
          const canvas = new PDFCanvas(this)
          canvas.origin.x = 30
          canvas.origin.y = 30
          canvas.font.size = 10
          canvas.textOut(0, -10, text)
          return this
        } finally {
          writingTitle = false
        }
      }
      return originalText.apply(this, arguments)
    }
    try {
      return originalExport.apply(this, arguments)
    } finally {
      PDFDocument.prototype.text = originalText
    }
  }
  exportWithUnicodeTitle.starumlChineseHeaderFix = true
  exporter.exportToPDF = exportWithUnicodeTitle
  return true
}
