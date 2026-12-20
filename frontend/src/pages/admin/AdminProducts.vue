<script setup>
import { ref } from 'vue'
import { api, won } from '../../api/client'
import { viewerImage } from '../../viewerImages'

const products = ref([])
const form = ref(null)
const error = ref('')
const load = async () => (products.value = await api('/admin/products'))

async function save() {
  error.value = ''
  const { id, ...body } = form.value
  try {
    await api(id ? `/admin/products/${id}` : '/admin/products', { method: id ? 'PUT' : 'POST', body })
    form.value = null
    await load()
  } catch (e) {
    error.value = e.message
  }
}

load().catch((e) => (error.value = e.message))
</script>

<template>
  <main class="page stack">
    <div class="head">
      <h1>상품 관리</h1>
      <button class="primary" @click="form = { name: '', price: 0, stock: 0, image_url: '', description: '' }">새 상품 등록</button>
    </div>
    <form v-if="form" class="panel stack" @submit.prevent="save">
      <h2>{{ form.id ? '상품 수정' : '새 상품 등록' }}</h2>
      <label>상품명<input v-model="form.name" required maxlength="100" /></label>
      <div class="cols">
        <label>가격(원)<input v-model.number="form.price" type="number" min="0" required /></label>
        <label>재고<input v-model.number="form.stock" type="number" min="0" required /></label>
      </div>
      <label>이미지 주소<input v-model="form.image_url" placeholder="/mock/p1.svg" /></label>
      <label>설명<textarea v-model="form.description" rows="2"></textarea></label>
      <p v-if="error" class="error">{{ error }}</p>
      <div class="actions"><button class="primary">저장</button><button type="button" @click="form = null">취소</button></div>
    </form>
    <p v-else-if="error" class="error">{{ error }}</p>
    <div class="table-scroll"><table>
      <thead><tr><th></th><th>상품</th><th>가격</th><th>재고</th><th></th></tr></thead>
      <tbody>
        <tr v-for="p in products" :key="p.id">
          <td><img :src="viewerImage(p.image_url)" alt="" class="thumb" /></td>
          <td>{{ p.name }}</td>
          <td class="num">{{ won(p.price) }}</td>
          <td class="num" :class="{ error: !p.stock }">{{ p.stock || '품절' }}</td>
          <td><button @click="form = { ...p }">수정</button></td>
        </tr>
      </tbody>
    </table></div>
  </main>
</template>

<style scoped>
.head { display: flex; justify-content: space-between; align-items: center; }
.panel { background: var(--surface); padding: 24px; border: 1px solid var(--line); border-radius: 16px; max-width: 600px; }
.cols { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.actions { display: flex; gap: 8px; }
.thumb { width: 48px; height: 48px; border-radius: 8px; object-fit: cover; }
</style>
