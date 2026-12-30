// Runs inside the rig's Signal K container (docker exec) and prints JSON.
//
//   node probe.js enable <package> [held ids]   start the plugin under test if
//                                    it is off, unless the overlay holds it off
//   node probe.js census             every plugin's state, plus the data model
const BASE = 'http://localhost:3000'

async function login() {
  const res = await fetch(`${BASE}/signalk/v1/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username: 'rig', password: 'rig' })
  })
  if (!res.ok) throw new Error(`login: HTTP ${res.status}`)
  return (await res.json()).token
}

async function api(token, path, body) {
  const res = await fetch(BASE + path, {
    method: body ? 'POST' : 'GET',
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    body: body && JSON.stringify(body)
  })
  if (!res.ok) throw new Error(`${path}: HTTP ${res.status}`)
  return res.json()
}

// The plugin list's own statusMessage looks a status up by the plugin's display
// name, but statuses are filed under its id. The event stream has them all,
// with their type, and with load failures filed under the package name.
function statuses(token) {
  return new Promise((resolve, reject) => {
    const url = `ws://localhost:3000/signalk/v1/stream?subscribe=none&serverevents=all&token=${token}`
    const ws = new WebSocket(url)
    const timer = setTimeout(() => reject(new Error('no PROVIDERSTATUS in 30 s')), 30000)
    ws.onerror = () => reject(new Error('event stream refused'))
    ws.onmessage = ({ data }) => {
      const event = JSON.parse(data)
      if (event.type !== 'PROVIDERSTATUS') return
      clearTimeout(timer)
      ws.close()
      resolve(event.data)
    }
  })
}

async function main([command, name, ...held]) {
  const token = await login()
  const plugins = await api(token, '/skServer/plugins')
  if (command === 'enable') {
    const plugin = plugins.find((p) => p.packageName === name)
    const was = plugin ? Boolean(plugin.data?.enabled) : null
    const isHeld = held.includes(plugin?.id)
    if (was === false && !isHeld) {
      await api(token, `/skServer/plugins/${plugin.id}/config`, {
        ...plugin.data,
        configuration: plugin.data?.configuration || {},
        enabled: true
      })
    }
    return { id: plugin?.id ?? null, was, held: isHeld }
  }
  return {
    plugins: plugins.map(({ id, packageName, version, keywords, bundled, data }) => ({
      id, packageName, version, keywords, bundled, enabled: Boolean(data?.enabled)
    })),
    statuses: await statuses(token),
    model: await api(token, '/signalk/v1/api/')
  }
}

main(process.argv.slice(2)).then(
  (out) => process.stdout.write(JSON.stringify(out), () => process.exit(0)),
  (err) => {
    console.error(String(err))
    process.exit(1)
  }
)
