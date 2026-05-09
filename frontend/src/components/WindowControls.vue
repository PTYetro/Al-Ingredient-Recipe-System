<template>
  <template v-if="isDesktop">
    <div class="window-drag-strip"></div>
    <div class="window-orb" @mouseenter="expanded = true" @mouseleave="expanded = false">
      <button class="orb-button close" title="关闭" @click="closeWindow">
        <el-icon><Close /></el-icon>
      </button>
      <div class="orb-menu" :class="{ expanded }">
        <button class="orb-button tray" title="最小化到托盘" @click="minimizeToTray">
          <el-icon><Minus /></el-icon>
        </button>
        <button class="orb-button maximize" :title="maximized ? '还原窗口' : '最大化窗口'" @click="toggleMaximize">
          <el-icon><CopyDocument v-if="maximized" /><FullScreen v-else /></el-icon>
        </button>
      </div>
    </div>
  </template>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref } from "vue";
import { Close, CopyDocument, FullScreen, Minus } from "@element-plus/icons-vue";

const expanded = ref(false);
const maximized = ref(false);
const isDesktop = computed(() => Boolean(window.electronWindow));
let removeListener;

onMounted(async () => {
  if (!window.electronWindow) return;
  maximized.value = await window.electronWindow.isMaximized();
  removeListener = window.electronWindow.onMaximizedChanged((value) => {
    maximized.value = value;
  });
});

onUnmounted(() => {
  if (removeListener) removeListener();
});

function closeWindow() {
  window.electronWindow?.close();
}

function minimizeToTray() {
  window.electronWindow?.minimizeToTray();
}

async function toggleMaximize() {
  if (!window.electronWindow) return;
  maximized.value = await window.electronWindow.toggleMaximize();
}
</script>
