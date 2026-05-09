<template>
  <div>
    <div class="page-header">
      <div>
        <h2 class="page-title">个人中心</h2>
        <div class="page-subtitle">查看与维护你的账号信息</div>
      </div>
    </div>

    <el-row :gutter="16">
      <el-col :span="14">
        <div class="section-card">
          <h3 class="page-title" style="font-size:16px">基本信息</h3>
          <el-form :model="form" label-width="100px" style="max-width: 480px">
            <el-form-item label="用户名">
              <el-input :value="userStore.user?.username" disabled />
            </el-form-item>
            <el-form-item label="角色">
              <el-tag :type="roleTagType">{{ roleLabel }}</el-tag>
            </el-form-item>
            <el-form-item label="昵称">
              <el-input v-model="form.nickname" placeholder="设置昵称" />
            </el-form-item>
            <el-form-item label="原密码" v-if="form.password">
              <el-input v-model="form.old_password" type="password" show-password />
            </el-form-item>
            <el-form-item label="新密码">
              <el-input v-model="form.password" type="password" show-password placeholder="留空表示不修改" />
            </el-form-item>
            <el-form-item>
              <el-button type="success" :loading="saving" @click="save">保存</el-button>
            </el-form-item>
          </el-form>
        </div>
      </el-col>
      <el-col :span="10">
        <div class="section-card">
          <h3 class="page-title" style="font-size:16px">活跃数据</h3>
          <div class="stat-row">
            <div class="stat">
              <div class="stat-num text-success">{{ stats.favorite }}</div>
              <div class="stat-label">收藏菜谱</div>
            </div>
            <div class="stat">
              <div class="stat-num" style="color:#e6a23c">{{ stats.cook }}</div>
              <div class="stat-label">烹饪记录</div>
            </div>
          </div>
        </div>

        <div class="section-card">
          <h3 class="page-title" style="font-size:16px">最近烹饪</h3>
          <div v-if="recent.length === 0" class="empty-tip">还没有烹饪记录</div>
          <div v-for="r in recent" :key="r.id" class="recent-row">
            <span class="recent-title">{{ r.recipe_title }}</span>
            <span class="muted">{{ r.created_at?.slice(0, 10) }}</span>
            <span class="rating">{{ '★'.repeat(r.rating) }}</span>
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from "vue";
import { ElMessage } from "element-plus";
import { useUserStore } from "../store/user";
import { userApi, favoriteApi, cookRecordApi, authApi } from "../api/modules";

const userStore = useUserStore();
const saving = ref(false);
const form = reactive({ nickname: "", password: "", old_password: "" });
const stats = reactive({ favorite: 0, cook: 0 });
const recent = ref([]);

const roleLabel = computed(() => {
  const r = userStore.user?.role;
  return r === "admin" ? "管理员" : r === "nutritionist" ? "营养师" : "普通用户";
});
const roleTagType = computed(() => {
  const r = userStore.user?.role;
  return r === "admin" ? "danger" : r === "nutritionist" ? "warning" : "success";
});

async function save() {
  saving.value = true;
  try {
    const payload = { nickname: form.nickname };
    if (form.password) {
      payload.password = form.password;
      payload.old_password = form.old_password;
    }
    const res = await userApi.updateMe(payload);
    userStore.setAuth(userStore.token, res.data);
    form.password = ""; form.old_password = "";
    ElMessage.success("已保存");
  } finally { saving.value = false; }
}

async function load() {
  form.nickname = userStore.user?.nickname || "";
  const fav = await favoriteApi.list();
  const cook = await cookRecordApi.list();
  stats.favorite = fav.data.total;
  stats.cook = cook.data.total;
  recent.value = cook.data.items.slice(0, 6);
}

onMounted(load);
</script>

<style scoped>
.stat-row { display: flex; gap: 16px; margin-top: 8px; }
.stat {
  flex: 1; text-align: center; padding: 16px;
  background: #f9fbf6; border-radius: 8px;
}
.stat-num { font-size: 28px; font-weight: 700; }
.stat-label { color: #909399; font-size: 12px; margin-top: 4px; }
.recent-row {
  display: flex; gap: 12px; align-items: center;
  padding: 8px 0; border-bottom: 1px dashed #ebeef5;
}
.recent-row:last-child { border-bottom: none; }
.recent-title { flex: 1; }
.rating { color: #e6a23c; }
</style>
