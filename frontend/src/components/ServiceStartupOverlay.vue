<template>
  <transition name="service-fade">
    <div v-if="visible" class="service-overlay">
      <div class="service-panel">
        <div class="service-spinner" :class="{ error: status.state === 'error' }"></div>
        <div class="service-title">{{ status.state === "error" ? "服务启动失败" : "正在启动服务" }}</div>
        <div class="service-message">{{ status.message || "正在启动服务，请稍等……" }}</div>
      </div>
    </div>
  </transition>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref } from "vue";

const status = ref({ state: "ready", message: "" });
const visible = computed(() => Boolean(window.electronWindow) && status.value.state !== "ready");
let removeListener;

onMounted(async () => {
  if (!window.electronWindow) return;
  status.value = await window.electronWindow.getBackendStatus();
  removeListener = window.electronWindow.onBackendStatus((nextStatus) => {
    status.value = nextStatus;
  });
});

onUnmounted(() => {
  if (removeListener) removeListener();
});
</script>
