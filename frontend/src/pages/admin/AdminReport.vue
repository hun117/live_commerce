<script setup>
import { computed, ref } from 'vue'
import { useRoute } from 'vue-router'
import { api, when, won } from '../../api/client'

const data = ref(null)
const error = ref('')
const showTable = ref(false)
api(`/admin/lives/${useRoute().params.id}/report`).then((d) => (data.value = d)).catch((e) => (error.value = e.message))

const r = computed(() => data.value?.report)
const pct = (x) => Math.round(x * 100) + '%'
const name = (pid) => data.value.products.find((p) => p.id === pid)?.name
// 단위가 다른 세 지표는 축을 섞지 않고 같은 시간축의 작은 차트 세 개로 나눈다
const SERIES = [['chats', '채팅'], ['clicks', '상품 클릭'], ['orders', '주문']]
const max = (key, floor = 1) => Math.max(floor, ...r.value.timeline.map((t) => t[key])) // 막대 높이는 0으로 나누지 않게 1부터
const pins = computed(() => r.value.marks.filter((m) => m.type === 'PRODUCT_PINNED'))
</script>

<template>
  <main class="page stack">
    <p v-if="error" class="error">{{ error }}</p>
    <template v-if="r">
      <div>
        <p class="muted num">{{ data.started_at ? when(data.started_at) + ' 방송' : '아직 방송 전' }}</p>
        <h1>{{ data.title }} 리포트</h1>
      </div>

      <dl class="kpis num">
        <div><dt>순 시청자</dt><dd>{{ r.unique_viewers }}</dd><small>최대 동시 {{ r.peak_viewers }}명</small></div>
        <div><dt>채팅</dt><dd>{{ r.chats }}</dd><small>시청자 {{ pct(r.chat_participation) }} 참여</small></div>
        <div><dt>주문</dt><dd>{{ r.orders }}</dd><small>구매자 {{ r.buyers }}명</small></div>
        <div><dt>구매 전환율</dt><dd>{{ pct(r.conversion) }}</dd><small>시청자 중 구매한 비율</small></div>
        <div><dt>주문 금액</dt><dd>{{ won(r.order_amount) }}</dd></div>
      </dl>

      <section class="stack">
        <div class="section-head">
          <h2>분 단위 흐름</h2>
          <button @click="showTable = !showTable">{{ showTable ? '차트로 보기' : '표로 보기' }}</button>
        </div>
        <p v-if="pins.length" class="muted">세로선은 상품을 고정한 시점이에요.</p>
        <div v-if="showTable" class="table-scroll"><table>
          <thead><tr><th>분</th><th v-for="[k, label] in SERIES" :key="k">{{ label }}</th></tr></thead>
          <tbody><tr v-for="t in r.timeline" :key="t.minute" class="num"><td>{{ t.minute }}분</td><td v-for="[k] in SERIES" :key="k">{{ t[k] }}</td></tr></tbody>
        </table></div>
        <template v-else>
          <figure v-for="[k, label] in SERIES" :key="k" class="spark">
            <figcaption>{{ label }} <span class="muted num">분당 최대 {{ max(k, 0) }}</span></figcaption>
            <div class="plot" :style="{ '--n': r.timeline.length }">
              <span v-for="m in pins" :key="'p' + m.minute + m.product_id" class="pin" :style="{ left: `calc(${m.minute} / var(--n) * 100%)` }" :title="`${m.minute}분 ${name(m.product_id)} 고정`"></span>
              <span v-for="t in r.timeline" :key="t.minute" class="col" tabindex="0" :aria-label="`${t.minute}분 ${label} ${t[k]}`">
                <i :style="{ height: (t[k] / max(k)) * 100 + '%' }"></i>
                <b class="tip num">{{ t.minute }}분 · {{ label }} {{ t[k] }}</b>
              </span>
            </div>
          </figure>
          <p class="axis muted num"><span>방송 시작</span><span>{{ r.timeline.length }}분</span></p>
        </template>
      </section>

      <section class="stack">
        <h2>상품별 성과</h2>
        <div class="table-scroll"><table>
          <thead><tr><th>상품</th><th>클릭</th><th>주문</th><th>주문 금액</th></tr></thead>
          <tbody>
            <tr v-for="p in r.products" :key="p.product_id" class="num">
              <td>{{ p.name }}</td><td>{{ p.clicks }}</td><td>{{ p.orders }}</td><td>{{ won(p.amount) }}</td>
            </tr>
          </tbody>
        </table></div>
      </section>
    </template>
  </main>
</template>

<style scoped>
.kpis { display: flex; flex-wrap: wrap; gap: 1px; background: var(--line); border: 1px solid var(--line); border-radius: 16px; overflow: hidden; margin: 0; }
.kpis div { flex: 1 1 160px; background: var(--surface); padding: 16px 20px; }
.kpis dt { font-size: .85rem; color: var(--muted); }
.kpis dd { margin: 0; font-size: 1.75rem; font-weight: 800; }
.kpis small { color: var(--muted); }
.section-head { display: flex; justify-content: space-between; align-items: center; }
.spark { margin: 0; background: var(--surface); padding: 14px 18px 8px; border: 1px solid var(--line); border-radius: 16px; }
.spark figcaption { font-weight: 700; font-size: .9rem; }
.plot { position: relative; display: flex; align-items: end; gap: 2px; height: 72px; margin-top: 6px; border-bottom: 1px solid var(--line); }
.col { position: relative; flex: 1; height: 100%; display: flex; align-items: end; outline-offset: 0; }
.col i { display: block; width: 100%; max-width: 24px; margin: 0 auto; background: var(--blue); border-radius: 4px 4px 0 0; }
.tip { display: none; position: absolute; bottom: 100%; left: 50%; transform: translateX(-50%); white-space: nowrap; background: var(--ink); color: #fff; font-size: .8rem; font-weight: 400; padding: 2px 8px; border-radius: 3px; z-index: 1; }
.col:hover .tip, .col:focus-visible .tip { display: block; }
.col:hover i { background: #1e2c9e; }
.pin { position: absolute; top: 0; bottom: 0; width: 2px; background: var(--onair); }
.axis { display: flex; justify-content: space-between; font-size: .85rem; margin-top: 4px; }
</style>
