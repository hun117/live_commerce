<script setup>
import { ref } from 'vue'

const status = ref('확인 중')
fetch('/api/health')
  .then((res) => res.json())
  .then((data) => (status.value = data.status))
  .catch(() => (status.value = '연결 실패'))
</script>

<template>
  <main>
    <h1>방송 목록</h1>
    <p>서버 상태: {{ status }}</p>
    <RouterLink to="/admin">관리자</RouterLink>
  </main>
</template>
