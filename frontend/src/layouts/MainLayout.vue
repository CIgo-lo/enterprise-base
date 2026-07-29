<template>
  <el-container style="height: 100vh;">
    <Sidebar :collapsed="collapsed" />
    <el-container>
      <Navbar :collapsed="collapsed" @toggle="collapsed = !collapsed" />
      <el-main style="background: #f0f2f5; overflow-y: auto;">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import Sidebar from './Sidebar.vue'
import Navbar from './Navbar.vue'

const collapsed = ref(false)
</script>
