<script setup>
import { ref, watch, computed } from 'vue'

const props = defineProps({
  /** 展示模式：country（国家统计）| center（数据中心详情）| null（空态） */
  mode: { type: String, default: null },
  /** 国家统计数据（mode=country） */
  country: { type: Object, default: null },
  /** 数据中心详情（mode=center） */
  center: { type: Object, default: null },
})

const emit = defineEmits(['close', 'select-center'])

// 年份色阶
function yearColor(y) {
  if (y == null) return '#8fa8c8'
  if (y <= 2010) return '#C5D9F1'
  if (y <= 2014) return '#99BBE6'
  if (y <= 2018) return '#6B9BD6'
  if (y <= 2022) return '#3D7BC6'
  return '#123C7E'
}

// 标签样式
function tagClass(t) {
  if (t.includes('AI') || t.includes('智算')) return 'ai'
  if (t.includes('超算')) return 'super'
  if (t.includes('存储')) return 'storage'
  return 'default'
}

const yearBars = computed(() => {
  if (!props.country) return []
  const yd = props.country.year_distribution || {}
  const max = Math.max(...Object.values(yd), 1)
  return Object.entries(yd)
    .map(([y, n]) => ({ y, n, ratio: n / max }))
    .sort((a, b) => a.y.localeCompare(b.y))
})
</script>

<template>
  <aside class="panel">
    <header class="panel-header">
      <span class="panel-title">{{ mode === 'center' ? '数据中心详情' : mode === 'country' ? '国家/地区概览' : '全球数据中心' }}</span>
      <button class="panel-close" @click="emit('close')">&times;</button>
    </header>

    <div class="panel-body">
      <!-- 空态 -->
      <div v-if="!mode" class="placeholder">
        <div class="ph-icon">🌍</div>
        <p>点击地球上的<b>国家</b>查看该国数据中心概览</p>
        <p>点击<b>数据点</b>查看单个数据中心详情</p>
      </div>

      <!-- 国家统计 -->
      <div v-else-if="mode === 'country' && country" class="card">
        <h2 class="card-title">{{ country.name_zh }} <span class="code">{{ country.code }}</span></h2>
        <div class="stat-row">
          <div class="stat">
            <div class="stat-num">{{ country.total }}</div>
            <div class="stat-label">数据中心</div>
          </div>
          <div class="stat">
            <div class="stat-num">{{ country.year_min ?? '—' }}<span class="small">~</span>{{ country.year_max ?? '—' }}</div>
            <div class="stat-label">启用年份区间</div>
          </div>
        </div>

        <h3 class="sec-title">类型分布</h3>
        <div class="type-chips">
          <span v-for="(n, t) in country.type_distribution" :key="t" class="chip">
            {{ t }} <b>{{ n }}</b>
          </span>
        </div>

        <h3 class="sec-title">年份分布</h3>
        <div class="year-bars">
          <div v-for="b in yearBars" :key="b.y" class="ybar">
            <div class="ybar-label">{{ b.y }}</div>
            <div class="ybar-track"><div class="ybar-fill" :style="{ width: (b.ratio * 100) + '%', background: yearColor(b.y == '待核实' ? null : +b.y) }" /></div>
            <div class="ybar-num">{{ b.n }}</div>
          </div>
        </div>

        <h3 class="sec-title">数据中心列表（{{ country.centers.length }}）</h3>
        <ul class="dc-list">
          <li v-for="c in country.centers" :key="c.id" class="dc-item" @click="emit('select-center', c)">
            <span class="dc-dot" :style="{ background: yearColor(c.year) }" />
            <div class="dc-info">
              <div class="dc-name">{{ c.name }}</div>
              <div class="dc-sub">{{ c.city }} · {{ c.year ?? '待核实' }}年 · {{ c.operator_type }}</div>
            </div>
            <span class="dc-arrow">›</span>
          </li>
        </ul>
      </div>

      <!-- 数据中心详情 -->
      <div v-else-if="mode === 'center' && center" class="card">
        <h2 class="card-title">{{ center.name }}</h2>
        <div class="meta">
          <div class="meta-item"><span class="meta-label">所在地区</span><span class="meta-value">{{ center.city }}</span></div>
          <div class="meta-item"><span class="meta-label">国家/地区</span><span class="meta-value">{{ center.country }}</span></div>
          <div class="meta-item"><span class="meta-label">启用年份</span><span class="meta-value">{{ center.year ?? '待核实' }}</span></div>
          <div class="meta-item"><span class="meta-label">运营方</span><span class="meta-value">{{ center.operator }}</span></div>
          <div class="meta-item"><span class="meta-label">类型</span><span class="meta-value">{{ center.operator_type }}</span></div>
        </div>
        <div class="tags">
          <span v-for="t in center.features" :key="t" class="tag" :class="tagClass(t)">{{ t }}</span>
        </div>
        <div class="scale"><b>规模：</b>{{ center.scale }}</div>
        <div class="source">📎 数据来源：{{ center.source }}</div>
      </div>
    </div>
  </aside>
</template>

<style scoped>
.panel {
  position: fixed;
  right: 0;
  top: 52px;
  bottom: 0;
  width: 400px;
  background: rgba(8, 14, 30, 0.95);
  backdrop-filter: blur(8px);
  border-left: 1px solid rgba(90, 130, 255, 0.15);
  box-shadow: -4px 0 24px rgba(0, 0, 0, 0.45);
  display: flex;
  flex-direction: column;
  color: #dbe6ff;
  z-index: 30;
}
.panel-header {
  padding: 18px 20px 14px;
  border-bottom: 1px solid rgba(90, 130, 255, 0.12);
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.panel-title { font-size: 16px; font-weight: 700; letter-spacing: 1px; }
.panel-close {
  cursor: pointer; font-size: 22px; color: #5a6d99; line-height: 1;
  background: none; border: none; padding: 0 4px; border-radius: 4px;
}
.panel-close:hover { color: #ff6b6b; }
.panel-body { flex: 1; overflow-y: auto; padding: 18px 20px; scrollbar-width: thin; }
.panel-body::-webkit-scrollbar { width: 5px; }
.panel-body::-webkit-scrollbar-thumb { background: #2a3a63; border-radius: 3px; }

.placeholder { text-align: center; padding: 60px 20px; color: #5a6d99; line-height: 2; }
.ph-icon { font-size: 52px; margin-bottom: 16px; opacity: .8; }

.card-title { font-size: 19px; font-weight: 700; margin-bottom: 16px; color: #fff; }
.code { font-size: 12px; color: #6ea8ff; background: rgba(110,168,255,.12); padding: 2px 8px; border-radius: 6px; margin-left: 6px; vertical-align: 2px; }

.stat-row { display: flex; gap: 12px; margin-bottom: 18px; }
.stat { flex: 1; background: rgba(110,168,255,.08); border: 1px solid rgba(110,168,255,.15); border-radius: 10px; padding: 12px; text-align: center; }
.stat-num { font-size: 22px; font-weight: 700; color: #6ea8ff; }
.stat-num .small { font-size: 13px; color: #5a6d99; }
.stat-label { font-size: 11px; color: #7d8fb0; margin-top: 4px; }

.sec-title { font-size: 13px; color: #7d8fb0; margin: 16px 0 10px; font-weight: 600; }
.type-chips { display: flex; flex-wrap: wrap; gap: 6px; }
.chip { font-size: 11px; background: rgba(110,168,255,.1); border: 1px solid rgba(110,168,255,.18); color: #a8c4ff; padding: 3px 10px; border-radius: 12px; }
.chip b { color: #6ea8ff; margin-left: 3px; }

.year-bars { display: flex; flex-direction: column; gap: 5px; }
.ybar { display: flex; align-items: center; gap: 8px; }
.ybar-label { width: 52px; font-size: 11px; color: #7d8fb0; text-align: right; }
.ybar-track { flex: 1; height: 10px; background: rgba(110,168,255,.08); border-radius: 5px; overflow: hidden; }
.ybar-fill { height: 100%; border-radius: 5px; }
.ybar-num { width: 22px; font-size: 11px; color: #a8c4ff; }

.dc-list { list-style: none; display: flex; flex-direction: column; gap: 8px; padding: 0; }
.dc-item { display: flex; align-items: center; gap: 10px; padding: 9px 10px; background: rgba(110,168,255,.05); border: 1px solid rgba(110,168,255,.1); border-radius: 8px; cursor: pointer; transition: all .15s; }
.dc-item:hover { background: rgba(110,168,255,.12); border-color: rgba(110,168,255,.3); }
.dc-dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }
.dc-info { flex: 1; min-width: 0; }
.dc-name { font-size: 12.5px; color: #dbe6ff; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.dc-sub { font-size: 10.5px; color: #5a6d99; margin-top: 2px; }
.dc-arrow { color: #3d5a99; font-size: 16px; }

.meta { display: grid; grid-template-columns: auto 1fr; gap: 8px 14px; font-size: 13px; margin-bottom: 14px; }
.meta-label { color: #5a6d99; }
.meta-value { color: #dbe6ff; font-weight: 500; }
.tags { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 14px; }
.tag { font-size: 11px; padding: 3px 10px; border-radius: 12px; background: rgba(110,168,255,.1); color: #a8c4ff; }
.tag.ai { background: rgba(255,180,80,.12); color: #ffc077; }
.tag.super { background: rgba(180,130,255,.14); color: #cfaeff; }
.tag.storage { background: rgba(80,220,160,.12); color: #7ee0b8; }
.scale { font-size: 12.5px; color: #a8c4ff; line-height: 1.7; background: rgba(110,168,255,.06); border-radius: 8px; padding: 10px 12px; margin-bottom: 12px; }
.source { font-size: 11px; color: #5a6d99; border-top: 1px solid rgba(90,130,255,.12); padding-top: 10px; line-height: 1.6; }
</style>
