'use strict'

// Electron editions. Never write files, change model data or execute commands.
const { ui, enumerations } = require('./zh-CN.json')
const path = require('path')
const own = (obj, key) => Object.prototype.hasOwnProperty.call(obj, key)
function tr(text) {
  if (typeof text !== 'string') return text
  if (own(ui, text)) return ui[text]
  const normalized = text.replace(/…$/, '...').replace(/\s+/g, ' ').trim()
  return own(ui, normalized) ? ui[normalized] : text
}
const values = obj => Object.values(obj || {})
let initialized = false

function attempt(section, run) {
  try { run() } catch (err) { console.warn('[staruml-zh-cn] ' + section, err) }
}

// Only literal text nodes of known controls. Never flatten or recreate a widget.
function literal(element, map = ui) {
  if (!element) return
  for (const node of element.childNodes) {
    if (node.nodeType !== 3) continue
    const original = node.nodeValue
    const key = original.trim().replace(/\s+/g, ' ')
    if (key && own(map, key) && map[key] !== key) {
      node.nodeValue = original.replace(original.trim(), () => map[key])
    }
  }
}

function translateMenus(list) {
  if (!Array.isArray(list)) return
  for (const entry of list) {
    if (!entry || typeof entry !== 'object') continue
    if (typeof entry.label === 'string') entry.label = tr(entry.label)
    // Recent-file paths are user content.
    if (entry.submenu && entry.id !== 'file.open-recent') translateMenus(entry.submenu)
  }
}

function translateToolbox(box) {
  for (const group of values(box.groups)) {
    if (typeof group.title === 'string') group.title = tr(group.title)
    if (typeof group.label === 'string') group.label = tr(group.label)
    literal(document.getElementById(group.htmlId))
  }
  for (const item of values(box.items)) {
    if (typeof item.title === 'string') item.title = tr(item.title)
    if (typeof item.label === 'string') item.label = tr(item.label)
    const el = document.getElementById(item.htmlId)
    if (el) literal(el.lastElementChild)
  }
  // Some tools share IDs across more than one group.
  for (const el of document.querySelectorAll('#ui-toolbox > li, #ui-toolbox li > span:not(.k-sprite), #ui-toolbox .k-link, #ui-toolbox .k-link > span:not(.k-sprite)')) literal(el)
}

function translatePreferences(service) {
  for (const pref of values(service.schemaMap)) {
    pref.name = tr(pref.name)
    for (const item of values(pref.schema)) {
      if (item.text) item.text = tr(item.text)
      if (item.description) item.description = tr(item.description)
      const button = item['default-button']
      if (button && button.text) button.text = tr(button.text)
      if (item.type === 'font') continue
      for (const opt of values(item.options)) {
        if (opt && typeof opt.text === 'string') opt.text = tr(opt.text)
      }
    }
  }
}

function translateQuickEdits(service) {
  function component(c) {
    if (c.hint) c.hint = tr(c.hint)
    for (const opt of values(c.items)) {
      if (opt && typeof opt.text === 'string' && own(opt, 'value')) opt.text = tr(opt.text)
    }
  }
  values(service.components).forEach(component)
  for (const def of values(service.quickedits)) values(def.components).forEach(component)
}

// Rows are regenerated on each selection. The second cell contains user values.
// Only enum labels with an explicit separate value attribute are localized.
function propertyRow(row) {
  const name = row.querySelector('td:first-child .property-name')
  if (!name) return
  const cell = name.parentElement
  const key = cell.textContent.trim()
  literal(cell)
  const prefix = name.textContent.trim()
  if (prefix.endsWith('.') && own(ui, prefix.slice(0, -1))) {
    name.textContent = ui[prefix.slice(0, -1)] + '.'
  }
  if (cell.textContent.trim() !== key && !cell.hasAttribute('title')) cell.title = key
  for (const opt of row.querySelectorAll('td:nth-child(2) label.k-select > select > option[value]')) {
    if (opt.textContent === opt.value && own(enumerations, opt.value)) literal(opt, enumerations)
  }
}

function watchProperties() {
  const table = document.querySelector('[data-id="propertyEditor"] .property-grid')
  if (!table) return
  for (const row of table.querySelectorAll('tr')) propertyRow(row)
  const observer = new MutationObserver(records => {
    for (const record of records) for (const el of record.addedNodes) {
      if (el.nodeType !== 1) continue
      if (el.tagName === 'TR') propertyRow(el)
      else if (el.tagName === 'TBODY') for (const row of el.rows) propertyRow(row)
    }
  })
  observer.observe(table, { childList: true, subtree: true })
}

function attributes(root, selector) {
  for (const el of root.querySelectorAll(selector)) {
    for (const key of ['title', 'placeholder', 'aria-label']) {
      const s = el.getAttribute(key)
      if (s && s !== tr(s)) el.setAttribute(key, tr(s))
    }
  }
}

function translatePanels() {
  for (const el of document.querySelectorAll([
    '#sidebar .view-header-title', '#model-explorer-holder .view-header-title', '#editors .view-header-title',
    '#editors .editor-view-header .header', '[data-id="styleEditor"] td:first-child',
    '[data-id="styleEditor"] td > div > div', '[data-id="styleEditor"] td > div > div > div',
    '.bottom-panel > .toolbar > .title', '#markdown-documentation .markdown-mode label.k-button'
  ].join(','))) literal(el)
  attributes(document, '#toolbar [title], #statusbar .item[title], #editors [data-id="styleEditor"] [title], #model-explorer-quick-search, #model-explorer-settings, #command-palette-input, #quick-find-input')
  const select = document.querySelector('#toolbox .select-button')
  if (select && !select.title) select.title = '选择'
}

function adjustLayout() {
  const style = document.createElement('style')
  style.id = 'staruml-zh-cn-layout'
  style.textContent = `
    .k-window .dialog .dialog-footer button, .license-activation-dialog .activate-button {
      white-space: nowrap; flex-shrink: 0;
    }
    .license-activation-dialog .dialog-body input { min-width: 0; }
    #editors [data-id="propertyEditor"] { container-type: inline-size; }
    #editors [data-id="propertyEditor"] .property-grid td:first-child:not([colspan]) {
      min-width: 4em; vertical-align: middle; padding-top: 2px; line-height: 1.35;
    }
    @container (max-width: 219px) {
      #editors [data-id="propertyEditor"] .editor-view-body { padding-inline: 9px; }
      #editors [data-id="propertyEditor"] .property-grid,
      #editors [data-id="propertyEditor"] .property-grid tbody,
      #editors [data-id="propertyEditor"] .property-grid tr { display: block; width: 100%; }
      #editors [data-id="propertyEditor"] .property-grid td {
        display: block; text-align: left; width: 100%; height: auto;
        padding: 2px 0; box-sizing: border-box;
      }
      #editors [data-id="propertyEditor"] .property-grid td:last-child { margin-bottom: 4px; }
    }
    #model-explorer #model-explorer-quick-search-wrapper { left: 90px !important; }
  `
  document.head.appendChild(style)
}

// Native file and message boxes are outside the HTML view. Translate only
// known literal titles or messages, leaving paths, filters and results intact.
function nativeDialogs(dialogs) {
  const allowed = new Set([
    'Save Project As', 'Export Diagram as PNG', 'Export Diagram as JPEG', 'Export Diagram as SVG', 'Print to PDF',
    'Select a folder where all diagrams to be exported as PNGs',
    'Select a folder where all diagrams to be exported as JPEGs',
    'Select a folder where all diagrams to be exported as SVGs',
    'No diagram to export.', 'No current diagram.', 'Lifeline should have a type.',
    'Views in clipboard cannot be pasted in this diagram.',
    'No views to copy or some fo selected views cannot be copied.',
    'To generate overview diagram, select a Package.',
    'To generate type hierarchy diagram, select a Package.',
    'To generate package structure diagram, select a Package.',
    'Boundary requires UML Standard Profile. Do you want to apply?',
    'Entity requires UML Standard Profile. Do you want to apply?',
    'Control requires UML Standard Profile. Do you want to apply?'
  ])
  for (const method of ['showOpenDialog', 'showOpenDialogAsync', 'showSaveDialog', 'showSaveDialogAsync',
    'showAlertDialog', 'showInfoDialog', 'showConfirmDialog']) {
    const original = dialogs[method]
    if (typeof original !== 'function') continue
    dialogs[method] = function (...args) {
      if (allowed.has(args[0])) args[0] = tr(args[0])
      return original.apply(this, args)
    }
  }
}

const controlSelectors = [
  '.dialog-footer button', '.dialog-toolbar label.k-button', '.preference-dialog .grid button',
  '.item-label', '.k-checkbox__label', '.element-picker .left span', '.element-list-picker .left span',
  '.tag-value-editor .tag-kind option[value]', '.tag-value-editor .tag-value-boolean option[value]',
  '.about-dialog .thirdparty', '.check-updates-dialog .main-message', '.color-dialog .dialog-body div',
  '.print-dialog td > div', '.print-dialog label', '.mermaid-dialog .dialog-body > div > div',
  '.mermaid-dialog .example-dropdown', '.dialog-message', '.license-activation-dialog .trial-not-expired > div',
  '.license-activation-dialog .trial-expired > div', '.license-activation-dialog .license-activated > div > div:first-child',
  '.license-activation-dialog button', '.license-activation-dialog a',
  '.unregistered-dialog .eval-msg', '.enter-license-dialog .dialog-body > div:first-child'
].join(',')

function dialogWindow(root) {
  const dlg = root.matches('.dialog') ? root : root.querySelector('.dialog')
  if (!dlg) return
  const wrapper = dlg.closest('.k-window') || root
  const title = wrapper.querySelector('.k-window-title')
  if (title) {
    if (dlg.matches('.tag-editor') && title.textContent.startsWith('Tag Editor - ')) {
      title.textContent = '标签编辑器 - ' + title.textContent.slice('Tag Editor - '.length)
    } else if (dlg.matches('.element-list-editor')) {
      const full = title.textContent
      const pos = full.lastIndexOf('.') + 1
      if (pos) title.textContent = full.slice(0, pos) + tr(full.slice(pos))
    } else literal(title)
  }
  for (const el of dlg.querySelectorAll(controlSelectors)) literal(el)
  attributes(dlg, 'input[placeholder], textarea[placeholder], input[title], button[title]')
  const prefs = dlg.querySelector('.item-section .grid')
  if (prefs && dlg.matches('.preference-dialog') && !prefs.hasAttribute('data-zh-observed')) {
    prefs.setAttribute('data-zh-observed', 'true')
    new MutationObserver(() => {
      for (const el of prefs.querySelectorAll('button')) literal(el)
    }).observe(prefs, { subtree: true, childList: true })
  }
}

function watchDialogs() {
  for (const el of document.querySelectorAll('.k-window, .dialog.instance')) dialogWindow(el)
  // Dialogs are mounted under body. Do not observe the canvas, model browser,
  // project text, Markdown preview, file names, or the contents of editors.
  const observer = new MutationObserver(records => {
    for (const record of records) for (const root of record.addedNodes) {
      if (root.nodeType !== 1 || !root.isConnected) continue
      if (root.matches('.k-window, .dialog.instance, .k-dialog-wrapper, .k-window-wrapper')) {
        attempt('dialog', () => dialogWindow(root))
      }
    }
  })
  observer.observe(document.body, { childList: true })
}

function init(app) {
  if (initialized || !app || typeof document === 'undefined') return
  initialized = true
  attempt('menus', () => {
    if (app.menu) translateMenus(app.menu.template)
    if (app.contextMenu) values(app.contextMenu.templatesBySelector).forEach(translateMenus)
  })
  if (app.toolbox) attempt('toolbox', () => translateToolbox(app.toolbox))
  if (app.preferences) attempt('preferences', () => translatePreferences(app.preferences))
  if (app.quickedits) attempt('quick edits', () => translateQuickEdits(app.quickedits))
  attempt('strings', () => {
    if (typeof app.getAppPath !== 'function') return
    const filename = path.join(app.getAppPath(), 'src', 'strings.js')
    const cached = require.cache[filename]
    if (!cached) return
    const strings = cached.exports
    for (const key of Object.keys(strings)) {
      if (!key.startsWith('KEYBOARD_')) strings[key] = tr(strings[key])
    }
  })
  attempt('commands', () => {
    if (!app.commands || !app.commands.commandNames) return
    const names = app.commands.commandNames
    const localize = id => { if (own(names, id)) names[id] = tr(names[id]) }
    Object.keys(names).forEach(localize)
    if (typeof app.commands.on === 'function') app.commands.on('commandRegistered', localize)
  })
  attempt('panels', translatePanels)
  attempt('layout', adjustLayout)
  if (app.dialogs) attempt('native dialogs', () => nativeDialogs(app.dialogs))
  attempt('properties', watchProperties)
  attempt('dialogs', watchDialogs)
  if (typeof app.once === 'function') app.once('app-ready', () => attempt('panels', translatePanels))
}

exports.init = init
