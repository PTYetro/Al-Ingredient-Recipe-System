<template>
  <router-view />
  <WindowControls />
  <ServiceStartupOverlay />
</template>

<script setup>
import ServiceStartupOverlay from "./components/ServiceStartupOverlay.vue";
import WindowControls from "./components/WindowControls.vue";
</script>

<style>
html,
body,
#app {
  height: 100%;
  margin: 0;
  font-family: "PingFang SC", "Microsoft YaHei", Arial, sans-serif;
  background: #f5f7fa;
  color: #303133;
}
</style>
