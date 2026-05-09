<template>
  <el-container class="layout-root">
    <el-aside :width="collapse ? '64px' : '220px'" class="sidebar">
      <div class="logo">
        <el-icon :size="22"><ForkSpoon /></el-icon>
        <span v-show="!collapse">智能食材菜谱系统</span>
      </div>
      <el-menu
        :default-active="route.path"
        :collapse="collapse"
        router
        class="sidebar-menu"
        background-color="#001e2c"
        text-color="#cfd8dc"
        active-text-color="#67c23a"
      >
        <el-menu-item index="/home"><el-icon><HomeFilled /></el-icon><template #title>首页</template></el-menu-item>
        <el-menu-item index="/detect"><el-icon><Camera /></el-icon><template #title>食材识别</template></el-menu-item>
        <el-menu-item index="/recommend"><el-icon><MagicStick /></el-icon><template #title>菜谱推荐</template></el-menu-item>
        <el-menu-item index="/recipes"><el-icon><Notebook /></el-icon><template #title>菜谱库</template></el-menu-item>
        <el-menu-item index="/favorites"><el-icon><StarFilled /></el-icon><template #title>我的收藏</template></el-menu-item>

        <template v-if="userStore.canPublish">
          <el-menu-item index="/publish"><el-icon><EditPen /></el-icon><template #title>发布菜谱</template></el-menu-item>
        </template>

        <template v-if="userStore.isAdmin">
          <el-menu-item index="/dashboard"><el-icon><DataAnalysis /></el-icon><template #title>数据面板</template></el-menu-item>
          <el-menu-item index="/train"><el-icon><Cpu /></el-icon><template #title>模型训练</template></el-menu-item>
          <el-menu-item index="/dataset"><el-icon><FolderOpened /></el-icon><template #title>数据集</template></el-menu-item>
          <el-menu-item index="/model"><el-icon><Box /></el-icon><template #title>模型管理</template></el-menu-item>
        </template>

        <el-menu-item index="/profile"><el-icon><User /></el-icon><template #title>个人中心</template></el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="topbar">
        <el-button text @click="collapse = !collapse">
          <el-icon :size="20"><Fold v-if="!collapse" /><Expand v-else /></el-icon>
        </el-button>
        <span class="topbar-title">{{ pageTitle }}</span>
        <div class="topbar-right">
          <el-tag size="small" :type="roleTagType">{{ roleLabel }}</el-tag>
          <el-dropdown trigger="click" @command="onCommand">
            <span class="user-chip">
              <el-avatar :size="28" style="background:#67c23a;color:#fff">{{ avatarChar }}</el-avatar>
              <span class="username">{{ userStore.user?.nickname || userStore.user?.username }}</span>
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile"><el-icon><User /></el-icon> 个人中心</el-dropdown-item>
                <el-dropdown-item divided command="logout"><el-icon><SwitchButton /></el-icon> 退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <el-main class="main-content">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, computed } from "vue";
import { useRoute, useRouter } from "vue-router";
import { ElMessage } from "element-plus";
import { useUserStore } from "../store/user";

const collapse = ref(false);
const route = useRoute();
const router = useRouter();
const userStore = useUserStore();

const titleMap = {
  home: "首页",
  detect: "食材识别",
  recommend: "菜谱推荐",
  recipes: "菜谱库",
  "recipe-detail": "菜谱详情",
  favorites: "我的收藏",
  profile: "个人中心",
  publish: "发布菜谱",
  dashboard: "数据面板",
  train: "模型训练",
  dataset: "数据集",
  model: "模型管理",
};
const pageTitle = computed(() => titleMap[route.name] || "");

const roleLabel = computed(() => {
  const role = userStore.user?.role;
  return role === "admin" ? "管理员" : role === "nutritionist" ? "营养师" : "普通用户";
});
const roleTagType = computed(() => {
  const role = userStore.user?.role;
  return role === "admin" ? "danger" : role === "nutritionist" ? "warning" : "success";
});

const avatarChar = computed(() => {
  const name = userStore.user?.nickname || userStore.user?.username || "U";
  return name.slice(0, 1).toUpperCase();
});

function onCommand(cmd) {
  if (cmd === "profile") router.push("/profile");
  if (cmd === "logout") {
    userStore.logout();
    ElMessage.success("已退出登录");
    router.push("/login");
  }
}
</script>

<style scoped>
.layout-root { height: 100vh; }
.sidebar {
  background:
    linear-gradient(180deg, rgba(0, 30, 44, 0.96), rgba(6, 52, 51, 0.98)),
    #001e2c;
  transition: width 0.28s cubic-bezier(0.2, 0.85, 0.25, 1);
  overflow: hidden;
  box-shadow: 18px 0 42px rgba(0, 30, 44, 0.16);
}
.logo {
  height: 60px;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 16px;
  color: #fff;
  font-size: 15px;
  font-weight: 600;
  background: linear-gradient(135deg, #002d3f 0%, #0b4b4a 100%);
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
  -webkit-app-region: drag;
}
.sidebar-menu { border-right: none; height: calc(100% - 60px); }
.sidebar-menu :deep(.el-menu-item) {
  height: 46px;
  line-height: 46px;
  margin: 4px 10px;
  border-radius: 10px;
}
.sidebar-menu :deep(.el-menu-item:hover),
.sidebar-menu :deep(.el-menu-item.is-active) {
  background: rgba(103, 194, 58, 0.13) !important;
  box-shadow: inset 3px 0 0 rgba(103, 194, 58, 0.9), 0 12px 28px rgba(0, 0, 0, 0.16);
}

.topbar {
  height: 60px;
  background: rgba(255, 255, 255, 0.82);
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0 92px 0 20px;
  border-bottom: 1px solid rgba(41, 89, 69, 0.1);
  box-shadow: 0 10px 32px rgba(30, 70, 48, 0.08);
  backdrop-filter: blur(18px);
  -webkit-app-region: drag;
}
.topbar-title { font-weight: 600; font-size: 16px; color: #303133; }
.topbar-right { margin-left: auto; display: flex; align-items: center; gap: 16px; }
.topbar :deep(.el-button),
.topbar-right,
.user-chip {
  -webkit-app-region: no-drag;
}

.user-chip {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 20px;
  border: 1px solid transparent;
}
.user-chip:hover { background: rgba(103, 194, 58, 0.08); border-color: rgba(103, 194, 58, 0.18); }
.username { font-size: 13px; color: #303133; }

.main-content {
  background:
    radial-gradient(circle at 10% 0%, rgba(103, 194, 58, 0.1), transparent 25%),
    radial-gradient(circle at 92% 8%, rgba(230, 162, 60, 0.12), transparent 24%),
    #f5f7fa;
  overflow: auto;
  padding: 20px;
}
</style>
