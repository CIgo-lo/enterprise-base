<template>
  <div class="dashboard">
    <h1>{{ title }}</h1>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const title = ref('仪表盘')
</script>

<style scoped lang="scss">
.dashboard {
  padding: 24px;
}
</style>
