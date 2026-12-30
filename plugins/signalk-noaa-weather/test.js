// Run by build.sh against the patched build, with a stub server and stub NWS.
const { test, beforeEach, afterEach } = require('node:test')
const assert = require('node:assert')
const path = require('node:path')

const dir = path.resolve(process.env.PLUGIN_DIR)
const fetchPath = require.resolve('node-fetch', { paths: [dir] })

let urls, reply, tree, errors, plugin
require.cache[fetchPath] = {
  id: fetchPath,
  filename: fetchPath,
  loaded: true,
  exports: async (url) => {
    urls.push(url)
    return { ok: true, json: async () => reply(url) }
  }
}
const createPlugin = require(dir)

const alert = (id, messageType = 'Alert') => ({
  properties: { id, messageType, headline: id, areaDesc: 'somewhere' }
})

const app = {
  debug() {},
  error(err) {
    errors.push(String(err))
  },
  setPluginStatus() {
    errors = []
  },
  setPluginError(msg) {
    errors.push(msg)
  },
  getSelfPath(p) {
    if (p === 'navigation.position') return tree.position
    if (p === 'notifications.noaa') return tree.noaa
    const id = p.replace('notifications.noaa.', '').replace('.value', '')
    return tree.noaa[id] && tree.noaa[id].value
  },
  handleMessage(_, delta) {
    for (const { values } of delta.updates) {
      for (const { path: p, value } of values) {
        tree.noaa[p.replace('notifications.noaa.', '')] = { value }
      }
    }
  }
}

beforeEach((t) => {
  t.mock.timers.enable({ apis: ['setTimeout', 'setInterval'] })
  urls = []
  errors = []
  tree = { position: { value: { latitude: 47.61234567, longitude: -122.4 } }, noaa: {} }
  reply = () => ({ features: [] })
  plugin = createPlugin(app)
})
afterEach(() => plugin.stop())

const settle = () => new Promise((resolve) => setImmediate(resolve))
async function start(t, options) {
  plugin.start({
    loadObservations: false,
    loadForcasts: false,
    sendNotifications: true,
    notificationsInterval: 60,
    ...options
  })
  t.mock.timers.tick(5000)
  await settle()
}
async function nextPoll(t) {
  t.mock.timers.tick(60000)
  await settle()
}
const state = (id) => tree.noaa[id] && tree.noaa[id].value.state

for (const notificationStates of [undefined, '', '  ']) {
  test(`states ${JSON.stringify(notificationStates)}: asks for the position only`, async (t) => {
    reply = () => ({ features: [alert('gale')] })
    await start(t, { notificationStates })
    assert.deepStrictEqual(urls, [
      'https://api.weather.gov/alerts/active?point=47.6123,-122.4000&status=actual'
    ])
    assert.strictEqual(state('gale'), 'alert')
  })
}

test('a configured list of states still works as before', async (t) => {
  await start(t, { notificationStates: 'WA,OR' })
  assert.deepStrictEqual(urls, [
    'https://api.weather.gov/alerts/active?area=WA&status=actual',
    'https://api.weather.gov/alerts/active?area=OR&status=actual'
  ])
})

test('an alert clears once the vessel has left its area', async (t) => {
  reply = (url) => ({ features: url.includes('47.6123') ? [alert('gale')] : [] })
  await start(t)
  assert.strictEqual(state('gale'), 'alert')
  tree.position = { value: { latitude: 48.5, longitude: -123 } }
  await nextPoll(t)
  assert.strictEqual(state('gale'), 'normal')
})

test('statewide alerts clear after switching to position', async (t) => {
  tree.noaa.spokane = { value: { id: 'spokane', sourceState: 'WA', state: 'alert' } }
  await start(t)
  assert.strictEqual(state('spokane'), 'normal')
})

test("another plugin's notifications are left alone", async (t) => {
  tree.noaa.swpc = { kp: { value: { state: 'alert' } } }
  tree.noaa.other = { value: { state: 'alert' } }
  const before = structuredClone(tree.noaa)
  await start(t)
  assert.deepStrictEqual(tree.noaa, before)
  assert.deepStrictEqual(errors, [])
})

test('no position: asks nothing, reports it, and recovers', async (t) => {
  const { position } = tree
  tree.position = undefined
  await start(t)
  assert.deepStrictEqual(urls, [])
  assert.strictEqual(errors.length, 1)
  tree.position = position
  await nextPoll(t)
  assert.strictEqual(urls.length, 1)
  assert.deepStrictEqual(errors, [])
})

test('a refused position is reported and standing alerts are kept', async (t) => {
  reply = () => ({ features: [alert('gale')] })
  await start(t)
  reply = () => ({ status: 400, detail: 'out of bounds' })
  await nextPoll(t)
  assert.strictEqual(state('gale'), 'alert')
  assert.match(errors[0], /out of bounds/)
})

test('an updated alert replaces the original and stays raised', async (t) => {
  reply = () => ({ features: [alert('gale-1')] })
  await start(t)
  reply = () => ({ features: [alert('gale-2', 'Update')] })
  await nextPoll(t)
  assert.strictEqual(state('gale-1'), 'normal')
  assert.strictEqual(state('gale-2'), 'alert')
})
