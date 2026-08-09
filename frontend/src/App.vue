<script setup>
import { ref, computed, onMounted } from 'vue'
import WorldMap from './components/WorldMap.vue'
import CountryMap from './components/CountryMap.vue'
import DetailPanel from './components/DetailPanel.vue'
import { zhName } from './countryMap'
import { COUNTRY_INFO } from './countryInfo'

// 视图：'world' 世界平面地图；'country' 该国地图
const view = ref('world')
const currentCountry = ref(null)     // 当前选中国家 code

// 数据中心详情面板
const centerDetail = ref(null)

// 顶栏国家下拉
const selectedCountry = ref('')

// 所有国家+数据点（从 window.__P1_CENTERS__ 内置读取，不依赖后端）
const allCenters = ref([])
const countryOptions = ref([])

onMounted(() => {
  if (window.__P1_CENTERS__ && Array.isArray(window.__P1_CENTERS__)) {
    allCenters.value = window.__P1_CENTERS__
    // 聚合国家下拉选项
    const map = new Map()
    for (const c of allCenters.value) {
      map.set(c.country_code, (map.get(c.country_code) || 0) + 1)
    }
    countryOptions.value = Array.from(map.entries())
      .map(([code, count]) => ({ code, name_zh: COUNTRY_INFO[code]?.name_zh || zhName(code), count }))
      .sort((a, b) => b.count - a.count)
  }
})

// 当前国家的中心点（从全集过滤）
const currentCenters = computed(() => {
  if (!currentCountry.value) return []
  return allCenters.value.filter(c => c.country_code === currentCountry.value)
})

// WorldMap 事件：点击国家
function onCountryClick(c) {
  currentCountry.value = c.code
  view.value = 'country'
  selectedCountry.value = c.code
  centerDetail.value = null
}

// CountryMap 事件：点击数据点
function onCountryPointClick(dcId) {
  openCenter(dcId)
}

// 打开数据中心详情
function openCenter(id) {
  if (id == null) return
  const c = allCenters.value.find(x => x.id === id)
  if (c) {
    centerDetail.value = c
  }
}

// 关闭详情面板
function closeDetail() {
  centerDetail.value = null
}

// 返回世界地图
function backToGlobe() {
  view.value = 'world'
  currentCountry.value = null
  selectedCountry.value = ''
  centerDetail.value = null
}

// 顶栏下拉跳转
function jumpCountry() {
  if (!selectedCountry.value) return
  currentCountry.value = selectedCountry.value
  view.value = 'country'
  centerDetail.value = null
}
</script>

<template>
  <div class="app">
    <!-- 顶栏 -->
    <header class="topbar">
      <h1 class="logo" @click="backToGlobe" style="cursor:pointer">🌍 全球大数据中心分布</h1>
      <div class="topbar-right">
        <select v-model="selectedCountry" class="country-select" @change="jumpCountry">
          <option value="" disabled>快速跳转国家…</option>
          <option v-for="c in countryOptions" :key="c.code" :value="c.code">
            {{ c.name_zh }}（{{ c.count }}）
          </option>
        </select>
      </div>
    </header>

    <!-- 主内容 -->
    <main class="main-area" :class="{ 'with-panel': centerDetail }">
      <!-- 视图 1: 世界平面地图 -->
      <WorldMap
        v-if="view === 'world'"
        @country-click="onCountryClick"
      />

      <!-- 视图 2: 该国地图 -->
      <CountryMap
        v-else
        :code="currentCountry"
        :centers="currentCenters"
        @center-click="onCountryPointClick"
        @back="backToGlobe"
      />

      <!-- 图例（仅世界视图） -->
      <div v-if="view === 'world'" class="legend">
        <div class="lg-title">数据中心年份</div>
        <div class="lg-bar" />
        <div class="bar-labels">
          <span>2010</span><span>2015</span><span>2020</span><span>2025</span>
        </div>
        <div class="lg-row"><span class="dot" style="background:#123C7E"></span> AI智算（近年新建）</div>
        <div class="lg-row"><span class="dot" style="background:#6B9BD6"></span> 通用云 / 传统</div>
        <div class="lg-note">点击国家 → 跳转到该国数据中心地图</div>
      </div>
    </main>

    <!-- 右侧详情弹窗（滑出式） -->
    <Transition name="slide-right">
      <DetailPanel
        v-if="centerDetail"
        mode="center"
        :center="centerDetail"
        @close="closeDetail"
      />
    </Transition>
  </div>
</template>

<style scoped>
* { margin: 0; padding: 0; box-sizing: border-box; }
.app {
  width: 100vw;
  height: 100vh;
  display: flex;
  background: radial-gradient(ellipse at center, #0a1226 0%, #05070f 70%);
  color: #dbe6ff;
  font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif;
  overflow: hidden;
}

.topbar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 52px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  background: rgba(8, 14, 30, 0.75);
  backdrop-filter: blur(8px);
  border-bottom: 1px solid rgba(90, 130, 255, 0.12);
  z-index: 20;
}
.logo { font-size: 17px; font-weight: 700; letter-spacing: 1px; }
.topbar-right { display: flex; align-items: center; gap: 12px; }
.country-select {
  background: rgba(110, 168, 255, 0.08);
  border: 1px solid rgba(110, 168, 255, 0.2);
  color: #dbe6ff;
  font-size: 12.5px;
  padding: 6px 10px;
  border-radius: 8px;
  cursor: pointer;
  outline: none;
  min-width: 180px;
}
.country-select option { background: #0a1226; color: #dbe6ff; }

/* 右侧详情弹窗滑入动画 */
.slide-right-enter-active,
.slide-right-leave-active { transition: transform 0.3s ease; }
.slide-right-enter-from,
.slide-right-leave-to { transform: translateX(100%); }

.main-area {
  flex: 1;
  position: relative;
  width: 100%;
  height: 100%;
  padding-top: 52px;          /* 让出顶栏 */
}

.legend {
  position: absolute;
  left: 16px;
  bottom: 18px;
  background: rgba(8, 14, 30, 0.8);
  backdrop-filter: blur(6px);
  border: 1px solid rgba(90, 130, 255, 0.15);
  border-radius: 10px;
  padding: 12px 16px;
  font-size: 11.5px;
  color: #7d8fb0;
  line-height: 1.9;
  z-index: 5;
  min-width: 200px;
}
.lg-title { font-size: 12px; font-weight: 700; color: #a8c4ff; margin-bottom: 6px; }
.lg-bar { height: 8px; border-radius: 4px; background: linear-gradient(90deg, #C5D9F1, #99BBE6, #6B9BD6, #3D7BC6, #123C7E); }
.bar-labels { display: flex; justify-content: space-between; font-size: 10px; margin-top: 2px; }
.lg-row { display: flex; align-items: center; gap: 8px; margin-top: 6px; }
.dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
.lg-note { margin-top: 8px; font-size: 10.5px; color: #5a6d99; border-top: 1px solid rgba(90,130,255,.12); padding-top: 6px; }
</style>
