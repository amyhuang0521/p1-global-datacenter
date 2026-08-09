<script setup>
import { ref, onMounted } from 'vue'
import GlobeMap from './components/GlobeMap.vue'
import DetailPanel from './components/DetailPanel.vue'
import { api } from './api'

// 状态
const mode = ref(null)          // 'country' | 'center' | null
const countryStats = ref(null)  // 国家统计数据
const centerDetail = ref(null)  // 数据中心详情
const activeCountry = ref(null) // 驱动地球转动
const focusPoint = ref(null)    // 聚焦某中心点
const countries = ref([])       // 国家列表（顶栏下拉）
const backendOk = ref(false)

// 顶栏国家跳转
const selectedCountry = ref('')

async function loadCountries() {
  try {
    countries.value = await api.countries()
    backendOk.value = true
  } catch (e) {
    backendOk.value = false
    console.error('后端不可用:', e)
  }
}

// 点击国家 → 加载统计并让地球转动
async function onCountryClick(c) {
  activeCountry.value = c.code
  selectedCountry.value = c.code
  try {
    countryStats.value = await api.countryStats(c.code)
    mode.value = 'country'
    focusPoint.value = null
  } catch (e) {
    console.error(e)
  }
}

// 点击数据点 → 加载详情
async function onCenterClick(c) {
  // c 可能是 GlobeMap 的简化点 {dcId} 或 DetailPanel 的 brief {id}
  const id = c.dcId ?? c.id
  if (id == null) return
  try {
    centerDetail.value = await api.center(id)
    focusPoint.value = { lon: centerDetail.value.lon, lat: centerDetail.value.lat, id }
    activeCountry.value = null
    mode.value = 'center'
  } catch (e) {
    console.error(e)
  }
}

function closePanel() {
  mode.value = null
  countryStats.value = null
  centerDetail.value = null
  activeCountry.value = null
  focusPoint.value = null
  selectedCountry.value = ''
}

// 顶栏下拉跳转
function jumpCountry() {
  const c = countries.value.find(x => x.code === selectedCountry.value)
  if (c) onCountryClick(c)
}

onMounted(loadCountries)
</script>

<template>
  <div class="app">
    <!-- 顶栏 -->
    <header class="topbar">
      <h1 class="logo">🌍 全球大数据中心分布</h1>
      <div class="topbar-right">
        <span v-if="!backendOk" class="backend-warn">⚠ 后端未连接</span>
        <select v-model="selectedCountry" class="country-select" @change="jumpCountry">
          <option value="" disabled>快速跳转国家…</option>
          <option v-for="c in countries" :key="c.code" :value="c.code">
            {{ c.name_zh }}（{{ c.count }}）
          </option>
        </select>
      </div>
    </header>

    <!-- 3D 地球 -->
    <main class="map-area">
      <GlobeMap
        :active-country="activeCountry"
        :focus-point="focusPoint"
        @country-click="onCountryClick"
        @center-click="onCenterClick"
      />

      <!-- 图例 -->
      <div class="legend">
        <div class="lg-title">数据中心年份</div>
        <div class="lg-bar" />
        <div class="lg-labels"><span>2010</span><span>2015</span><span>2020</span><span>2025</span></div>
        <div class="lg-row"><span class="dot" style="background:#123C7E"></span> AI智算（近年新建）</div>
        <div class="lg-row"><span class="dot" style="background:#6B9BD6"></span> 通用云 / 传统</div>
        <div class="lg-note">国家色深 = 数据中心数量 · 拖动旋转 · 滚轮缩放</div>
      </div>
    </main>

    <!-- 右侧详情面板 -->
    <DetailPanel
      :mode="mode"
      :country="countryStats"
      :center="centerDetail"
      @close="closePanel"
      @select-center="onCenterClick"
    />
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
  right: 380px;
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
.backend-warn { font-size: 12px; color: #ffb057; }
.country-select {
  background: rgba(110, 168, 255, 0.08);
  border: 1px solid rgba(110, 168, 255, 0.2);
  color: #dbe6ff;
  font-size: 12.5px;
  padding: 6px 10px;
  border-radius: 8px;
  cursor: pointer;
  outline: none;
}
.country-select option { background: #0a1226; }

.map-area { flex: 1; position: relative; }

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
.lg-labels { display: flex; justify-content: space-between; font-size: 10px; margin-top: 2px; }
.lg-row { display: flex; align-items: center; gap: 8px; margin-top: 6px; }
.dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
.lg-note { margin-top: 8px; font-size: 10.5px; color: #5a6d99; border-top: 1px solid rgba(90,130,255,.12); padding-top: 6px; }
</style>
