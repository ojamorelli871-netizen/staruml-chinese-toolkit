'use strict'

// If a user upgrades to the QuickJS edition, never evaluate the Electron module.
exports.init = function () {
  if (typeof document === 'undefined' || typeof global === 'undefined' || !global.app) return
  const host = global.app
  const version = String(host.version || (host.metadata && host.metadata.version) || '')
  if (!/^v?[4-7]\.\d+(?:\.\d+)?(?:[-+].*)?$/.test(version)) return
  require('./classic').init(host)
  if (version === '4.1.6') {
    try { require('./pdf-header-v4').install(host) }
    catch (error) { console.warn('[Chinese interface] PDF title compatibility unavailable:', error.message) }
  }
}
