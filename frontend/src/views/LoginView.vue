<template>
  <div class="login-page">
    <div class="hero">
      <h1 class="hero-title">基于 YOLOv5 的<br/>智能食材识别与菜谱推荐系统</h1>
      <p class="hero-sub">拍一张食材，秒推菜谱 — 让烹饪不再发愁</p>
      <div class="features">
        <div class="feature"><el-icon :size="20"><Camera /></el-icon><span>YOLOv5 自动识别</span></div>
        <div class="feature"><el-icon :size="20"><MagicStick /></el-icon><span>食材匹配推荐</span></div>
        <div class="feature"><el-icon :size="20"><Notebook /></el-icon><span>30+ 精选菜谱</span></div>
        <div class="feature"><el-icon :size="20"><DataAnalysis /></el-icon><span>管理员仪表盘</span></div>
      </div>
    </div>

    <el-card class="login-card" shadow="hover">
      <template #header>
        <div class="card-title">
          {{ mode === 'login' ? '账号登录' : '注册新账号' }}
          <el-link
            type="success" :underline="false"
            @click="mode = mode === 'login' ? 'register' : 'login'"
          >
            {{ mode === 'login' ? '没有账号？注册' : '返回登录' }}
          </el-link>
        </div>
      </template>

      <el-form :model="form" :rules="rules" ref="formRef" label-position="top" @keyup.enter="submit">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" placeholder="请输入用户名" :prefix-icon="User" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="form.password" type="password" show-password placeholder="请输入密码" :prefix-icon="Lock" />
        </el-form-item>
        <el-form-item v-if="mode === 'register'" label="角色" prop="role">
          <el-radio-group v-model="form.role">
            <el-radio value="user">普通用户</el-radio>
            <el-radio value="nutritionist">营养师（可发布菜谱）</el-radio>
          </el-radio-group>
        </el-form-item>

        <el-button type="success" size="large" class="submit-btn" :loading="loading" @click="submit">
          {{ mode === 'login' ? '登 录' : '注 册' }}
        </el-button>
      </el-form>

      <div class="hint">
        <div class="hint-title">演示账号</div>
        <div class="hint-row"><el-tag size="small" type="danger">管理员</el-tag><code>admin / admin</code></div>
        <div class="hint-row"><el-tag size="small" type="warning">营养师</el-tag><code>dietitian / 123456</code></div>
        <div class="hint-row"><el-tag size="small" type="success">普通</el-tag><code>alice / 123456</code></div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from "vue";
import { useRouter, useRoute } from "vue-router";
import { ElMessage } from "element-plus";
import { User, Lock } from "@element-plus/icons-vue";
import { authApi } from "../api/modules";
import { useUserStore } from "../store/user";

const mode = ref("login");
const loading = ref(false);
const formRef = ref();
const router = useRouter();
const route = useRoute();
const userStore = useUserStore();

const form = reactive({
  username: "",
  password: "",
  role: "user",
});

const rules = {
  username: [{ required: true, message: "请输入用户名", trigger: "blur" }],
  password: [{ required: true, message: "请输入密码", trigger: "blur" },
             { min: 4, message: "密码至少4位", trigger: "blur" }],
};

async function submit() {
  await formRef.value.validate().catch(() => null);
  if (!form.username || !form.password) return;
  loading.value = true;
  try {
    const fn = mode.value === "login" ? authApi.login(form.username, form.password)
                                      : authApi.register(form);
    const res = await fn;
    userStore.setAuth(res.data.token, res.data.user);
    ElMessage.success(mode.value === "login" ? "登录成功" : "注册成功，已自动登录");
    const target = route.query.redirect || "/home";
    router.push(target);
  } finally {
    loading.value = false;
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  background: linear-gradient(135deg, #f0fff4 0%, #d6f5d6 50%, #c2e7c2 100%);
  align-items: center;
  justify-content: center;
  gap: 60px;
  padding: 40px;
}
.hero {
  max-width: 460px;
  color: #1d3a1d;
}
.hero-title {
  font-size: 34px;
  line-height: 1.3;
  font-weight: 700;
  margin: 0 0 16px;
  color: #1d3a1d;
}
.hero-sub {
  font-size: 15px;
  color: #4d6b4d;
  margin-bottom: 28px;
}
.features {
  display: grid;
  grid-template-columns: repeat(2, minmax(180px, 1fr));
  gap: 12px;
}
.feature {
  display: flex;
  align-items: center;
  gap: 10px;
  background: rgba(255, 255, 255, 0.7);
  padding: 12px 14px;
  border-radius: 10px;
  font-size: 14px;
  color: #2c4a2c;
  backdrop-filter: blur(4px);
}

.login-card {
  width: 380px;
  border-radius: 14px;
}
.card-title {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 16px;
  font-weight: 600;
}
.submit-btn { width: 100%; }

.hint {
  margin-top: 18px;
  padding: 12px;
  border-radius: 8px;
  background: #f9fbf6;
  border: 1px dashed #c2e7c2;
  font-size: 12px;
}
.hint-title { color: #67c23a; font-weight: 600; margin-bottom: 6px; }
.hint-row { display: flex; align-items: center; gap: 8px; margin-top: 4px; }
.hint-row code { background: #fff; padding: 1px 6px; border-radius: 4px; color: #303133; }

@media (max-width: 900px) {
  .login-page { flex-direction: column; }
  .hero-title { font-size: 24px; }
}
</style>
