const localVideo = document.getElementById("localVideo");
const remoteVideo = document.getElementById("remoteVideo");
const cameraBtn = document.getElementById("cameraBtn");
const callBtn = document.getElementById("callBtn");
const status = document.getElementById("status");

// 1. WebSocket 연결
const protocol = location.protocol === "https:" ? "wss" : "ws";
const ws = new WebSocket(`${protocol}://${location.host}/ws`);

let localStream;
let pendingCandidates = [];

// 2. WebRTC 객체 생성
const pc = new RTCPeerConnection({
    iceServers: [
        { urls: "stun:stun.l.google.com:19302" }
    ]
});

ws.onopen = () => {
    status.textContent = "서버 연결 완료";
    callBtn.disabled = !localStream;
};

ws.onclose = () => {
    status.textContent = "서버 연결 종료";
    callBtn.disabled = true;
};

// 3. 카메라 및 마이크 활성화
async function startCamera() {
    if (localStream) return;

    localStream = await navigator.mediaDevices.getUserMedia({
        video: true,
        audio: true
    });

    localVideo.srcObject = localStream;

    // WebRTC 연결에 영상 및 음성 트랙 추가
    localStream.getTracks().forEach(track => {
        pc.addTrack(track, localStream);
    });

    cameraBtn.disabled = true;
    callBtn.disabled = ws.readyState !== WebSocket.OPEN;
}

cameraBtn.onclick = startCamera;

// 4. 상대방의 영상 및 음성 수신
pc.ontrack = (event) => {
    remoteVideo.srcObject = event.streams[0];
};

// 5. ICE Candidate 전달
pc.onicecandidate = (event) => {
    if (event.candidate) {
        ws.send(JSON.stringify({
            type: "candidate",
            candidate: event.candidate
        }));
    }
};

// 6. 통화 시작 (Offer 생성)
callBtn.onclick = async () => {
    callBtn.disabled = true;

    const offer = await pc.createOffer();

    await pc.setLocalDescription(offer);

    ws.send(JSON.stringify({
        type: "offer",
        offer: pc.localDescription
    }));
};

// 대기 중인 ICE Candidate 처리
async function flushCandidates() {
    for (const candidate of pendingCandidates) {
        await pc.addIceCandidate(candidate);
    }

    pendingCandidates = [];
}

// 7. Signaling 메시지 수신
ws.onmessage = async (event) => {
    const data = JSON.parse(event.data);

    if (data.type === "offer") {
        // 상대방의 연결 요청 수신
        await startCamera();

        callBtn.disabled = true;

        await pc.setRemoteDescription(data.offer);
        await flushCandidates();

        // Answer 생성
        const answer = await pc.createAnswer();

        await pc.setLocalDescription(answer);

        ws.send(JSON.stringify({
            type: "answer",
            answer: pc.localDescription
        }));
    }

    else if (data.type === "answer") {
        await pc.setRemoteDescription(data.answer);
        await flushCandidates();
    }

    else if (data.type === "candidate") {
        if (pc.remoteDescription) {
            await pc.addIceCandidate(data.candidate);
        } else {
            pendingCandidates.push(data.candidate);
        }
    }
};

// 8. WebRTC 연결 상태 확인
pc.onconnectionstatechange = () => {
    status.textContent = `WebRTC 상태: ${pc.connectionState}`;
};