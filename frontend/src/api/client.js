const TOKEN_KEY = 'adminToken'

export const adminToken = {
  get: () => localStorage.getItem(TOKEN_KEY),
  set: (t) => localStorage.setItem(TOKEN_KEY, t),
  clear: () => localStorage.removeItem(TOKEN_KEY),
}

export async function api(path, { method = 'GET', body } = {}) {
  const headers = {}
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  if (adminToken.get()) headers['X-Admin-Token'] = adminToken.get()
  const res = await fetch('/api' + path, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) })
  if (!res.ok) {
    const data = await res.json().catch(() => ({}))
    throw new Error(typeof data.detail === 'string' ? data.detail : `요청을 처리하지 못했습니다 (${res.status})`)
  }
  return res.status === 204 ? null : res.json()
}

// 시청자 식별: 로그인 없이 브라우저마다 세션 ID 하나 (crypto.randomUUID는 HTTP에서 쓸 수 없어 직접 만든다)
export function viewer() {
  let id = localStorage.getItem('sessionId')
  if (!id) {
    id = Date.now().toString(36) + Math.random().toString(36).slice(2, 10)
    localStorage.setItem('sessionId', id)
  }
  return { sessionId: id, nickname: localStorage.getItem('nickname') || '' }
}

export const saveNickname = (name) => localStorage.setItem('nickname', name)

export const won = (n) => n.toLocaleString('ko-KR') + '원'

export const when = (iso) => new Date(iso).toLocaleString('ko-KR', {
  month: 'long', day: 'numeric', weekday: 'short', hour: '2-digit', minute: '2-digit',
})

export function day(iso) {
  const d = new Date(iso)
  const days = Math.round((new Date(iso).setHours(0, 0, 0, 0) - new Date().setHours(0, 0, 0, 0)) / 864e5)
  const date = days === 0 ? '오늘' : days === 1 ? '내일' : d.toLocaleDateString('ko-KR', { month: 'long', day: 'numeric' })
  return `${date} ${d.toLocaleTimeString('ko-KR', { hour: 'numeric', minute: '2-digit' })}`
}

export function openSocket(liveId, params, onMessage, token) {
  const proto = location.protocol === 'https:' ? 'wss' : 'ws'
  const ws = new WebSocket(`${proto}://${location.host}/ws/lives/${liveId}?${new URLSearchParams(params)}`)
  if (token) ws.onopen = () => ws.send(JSON.stringify({ type: 'auth', token }))
  ws.onmessage = (e) => onMessage(JSON.parse(e.data))
  return ws
}
