// MediaMTX WHIP(송출)·WHEP(시청). nginx가 /media/를 lc-media:8889로 전달한다.
async function negotiate(pc, url, headers = {}) {
  await pc.setLocalDescription(await pc.createOffer())
  // ICE 후보를 다 모은 뒤 한 번에 보낸다 (같은 내부망이라 금방 끝난다)
  await new Promise((resolve) => {
    if (pc.iceGatheringState === 'complete') return resolve()
    pc.addEventListener('icegatheringstatechange', () => pc.iceGatheringState === 'complete' && resolve())
    setTimeout(resolve, 2000)
  })
  const res = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/sdp', ...headers }, body: pc.localDescription.sdp })
  if (res.status === 401) throw new Error('송출 권한이 없습니다. 관리자로 다시 로그인하세요.')
  if (!res.ok) throw new Error(`미디어 서버에 연결하지 못했습니다 (${res.status})`)
  await pc.setRemoteDescription({ type: 'answer', sdp: await res.text() })
  const loc = res.headers.get('Location')
  return loc && (loc.startsWith('/media/') ? loc : '/media' + loc)
}

export async function publish(liveId, stream, token) {
  const pc = new RTCPeerConnection()
  stream.getTracks().forEach((t) => pc.addTrack(t, stream))
  // MediaMTX 녹화(fMP4)는 VP8을 저장하지 못해 다시보기가 소리만 남는다. H.264를 먼저 고른다
  const codecs = RTCRtpSender.getCapabilities('video').codecs
  const h264 = (c) => c.mimeType === 'video/H264'
  pc.getTransceivers().find((t) => t.sender.track?.kind === 'video')
    ?.setCodecPreferences([...codecs.filter(h264), ...codecs.filter((c) => !h264(c))])
  const session = await negotiate(pc, `/media/live/${liveId}/whip`, { Authorization: `Bearer ${token}` })
  return {
    async stop() {
      if (session) await fetch(session, { method: 'DELETE' }).catch(() => {})
      pc.close()
    },
  }
}

export async function play(liveId, video) {
  const pc = new RTCPeerConnection()
  pc.addTransceiver('video', { direction: 'recvonly' })
  pc.addTransceiver('audio', { direction: 'recvonly' })
  const stream = new MediaStream()
  pc.ontrack = (e) => stream.addTrack(e.track)
  video.srcObject = stream
  await negotiate(pc, `/media/live/${liveId}/whep`)
  return pc
}
