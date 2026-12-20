<script setup>
import { ref } from 'vue'
import { useRoute } from 'vue-router'
import { api, when, won } from '../../api/client'

const live = ref(null)
const error = ref('')
api(`/lives/${useRoute().params.id}`).then((d) => (live.value = d)).catch((e) => (error.value = e.message))
</script>

<template>
  <main class="page stack">
    <p v-if="error" class="error">{{ error }}</p>
    <template v-else-if="live">
      <h1>{{ live.title }}</h1>
      <p class="muted num">{{ live.started_at && when(live.started_at) }} 방송</p>
      <div v-if="live.replay_url" class="frame replay">
        <video :src="live.replay_url" controls playsinline></video>
      </div>
      <p v-else>이 방송은 다시보기 영상이 없어요.</p>
      <h2>방송에서 소개한 상품</h2>
      <p class="muted">다시보기에서는 구매할 수 없어요. 방송 당시 가격이 아니라 현재 가격입니다.</p>
      <ul class="products">
        <li v-for="p in live.products" :key="p.id"><img :src="p.image_url" alt="" /><span>{{ p.name }}</span><b class="num">{{ won(p.price) }}</b></li>
      </ul>
    </template>
  </main>
</template>

<style scoped>
.replay { max-width: 880px; }
.products { list-style: none; padding: 0; background: var(--surface); border-radius: var(--radius); max-width: 880px; }
.products li { display: flex; align-items: center; gap: 12px; padding: 10px 12px; border-bottom: 1px solid var(--line); }
.products img { width: 56px; height: 56px; border-radius: 4px; }
.products span { flex: 1; }
</style>
