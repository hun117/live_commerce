<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { adminToken, api } from '../../api/client'

const router = useRouter()
const password = ref('')
const error = ref('')

async function login() {
  error.value = ''
  try {
    await api('/admin/login', { method: 'POST', body: { password: password.value } })
    adminToken.set(password.value)
    router.push('/admin')
  } catch (e) {
    error.value = e.message
  }
}
</script>

<template>
  <main class="page">
    <form class="login stack" @submit.prevent="login">
      <h1>관리자 로그인</h1>
      <label>비밀번호<input v-model="password" type="password" autocomplete="current-password" required /></label>
      <p v-if="error" class="error">{{ error }}</p>
      <button class="primary">로그인</button>
    </form>
  </main>
</template>

<style scoped>
.login { max-width: 380px; margin: 48px auto 0; background: var(--surface); padding: 32px; border: 1px solid var(--line); border-radius: 16px; }
</style>
