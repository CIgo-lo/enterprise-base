<template>
  <div class="not-found-page">
    <div class="not-found-content">
      <div class="status-code">404</div>
      <h2 class="message">页面不存在</h2>
      <p class="description">抱歉，您访问的页面不存在或已被移除</p>
      <el-button type="primary" size="large" @click="goHome">
        返回首页
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'

const router = useRouter()

function goHome() {
  router.push('/')
}
</script>

<style scoped lang="scss">
.not-found-page {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: #f0f2f5;
}

.not-found-content {
  text-align: center;
  padding: 48px 64px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
  max-width: 480px;
  width: 100%;
}

.status-code {
  font-size: 96px;
  font-weight: 700;
  color: #409eff;
  line-height: 1.2;
  margin-bottom: 16px;
}

.message {
  font-size: 22px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 12px;
}

.description {
  font-size: 14px;
  color: #909399;
  margin-bottom: 32px;
}
</style>
