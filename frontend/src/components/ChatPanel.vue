<script setup>
import { nextTick, ref, watch } from 'vue'
const props = defineProps({ messages: Array, disabled: Boolean, placeholder: String })
const emit = defineEmits(['send'])
const text = ref('')
const list = ref(null)

watch(() => props.messages.length, async () => {
  await nextTick()
  if (list.value) list.value.scrollTop = list.value.scrollHeight
})

function send() {
  if (!text.value.trim()) return
  emit('send', text.value.trim())
  text.value = ''
}
</script>

<template>
  <section class="chat" aria-label="채팅">
    <ol ref="list" class="messages" aria-live="polite">
      <li v-if="!messages.length" class="muted">첫 채팅을 남겨 보세요.</li>
      <li v-for="(m, i) in messages" :key="i" :class="{ host: m.admin }">
        <b>{{ m.admin ? '진행자' : m.nickname }}</b> {{ m.text }}
      </li>
    </ol>
    <slot />
    <form class="send" @submit.prevent="send">
      <input v-model="text" :disabled="disabled" :placeholder="placeholder || '채팅 입력'" maxlength="200" aria-label="채팅 입력" />
      <button class="primary" :disabled="disabled || !text.trim()">보내기</button>
    </form>
  </section>
</template>

<style scoped>
.chat { display: flex; flex-direction: column; background: var(--surface); border: 1px solid var(--line); border-radius: 16px; overflow: hidden; min-height: 0; height: 100%; }
.messages { list-style: none; margin: 0; padding: 12px 14px; overflow-y: auto; flex: 1; min-height: 240px; }
.messages li + li { margin-top: 6px; }
.messages b { margin-right: 6px; }
.host b { background: var(--blue); color: #fff; padding: 0 6px; border-radius: 3px; }
.send { display: flex; gap: 8px; padding: 10px; border-top: 1px solid var(--line); }
</style>
