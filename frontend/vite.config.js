import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// https://vite.dev/config/
// base: './' 让构建产物的 JS/CSS 用相对路径，兼容 file:// 打开与任意子路径部署
export default defineConfig({
  plugins: [vue()],
  base: './',
})
