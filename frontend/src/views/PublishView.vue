<template>
  <div>
    <div class="page-header">
      <div>
        <h2 class="page-title">发布菜谱</h2>
        <div class="page-subtitle">营养师 / 管理员可发布新菜谱</div>
      </div>
    </div>

    <div class="section-card">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px" style="max-width: 720px">
        <el-form-item label="标题" prop="title">
          <el-input v-model="form.title" placeholder="例如：番茄炒蛋" />
        </el-form-item>
        <el-form-item label="简介" prop="description">
          <el-input v-model="form.description" type="textarea" rows="2" placeholder="一句话介绍这道菜" />
        </el-form-item>
        <el-form-item label="难度" prop="difficulty">
          <el-radio-group v-model="form.difficulty">
            <el-radio-button value="easy">简单</el-radio-button>
            <el-radio-button value="medium">中等</el-radio-button>
            <el-radio-button value="hard">困难</el-radio-button>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="所需时间">
          <el-input-number v-model="form.cook_minutes" :min="5" :max="300" /> 分钟
        </el-form-item>
        <el-form-item label="食材">
          <div class="ing-list">
            <div v-for="(ing, idx) in form.ingredients" :key="idx" class="ing-row">
              <el-input v-model="ing.name" placeholder="食材名（如：苹果）" style="width:240px" />
              <el-input v-model="ing.amount" placeholder="用量（如：2个）" style="width:160px" />
              <el-button text type="danger" @click="form.ingredients.splice(idx,1)">
                <el-icon><Delete /></el-icon>
              </el-button>
            </div>
            <el-button @click="form.ingredients.push({ name:'', amount:'适量' })">
              <el-icon><Plus /></el-icon> 添加食材
            </el-button>
          </div>
        </el-form-item>
        <el-form-item label="制作步骤">
          <el-input v-model="form.steps" type="textarea" rows="6" placeholder="1. ...&#10;2. ..." />
        </el-form-item>
        <el-form-item>
          <el-button type="success" :loading="submitting" @click="submit">发布</el-button>
          <el-button @click="reset">重置</el-button>
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from "vue";
import { useRouter } from "vue-router";
import { ElMessage } from "element-plus";
import { recipeApi } from "../api/modules";

const router = useRouter();
const formRef = ref();
const submitting = ref(false);

const initial = () => ({
  title: "",
  description: "",
  difficulty: "easy",
  cook_minutes: 30,
  steps: "",
  ingredients: [{ name: "", amount: "适量" }],
});
const form = reactive(initial());

const rules = {
  title: [{ required: true, message: "请输入标题", trigger: "blur" }],
  description: [{ required: true, message: "请输入简介", trigger: "blur" }],
};

async function submit() {
  await formRef.value.validate().catch(() => null);
  if (!form.title || !form.description) return;
  const ings = form.ingredients.filter((i) => i.name.trim());
  if (ings.length === 0) { ElMessage.warning("至少添加一个食材"); return; }
  submitting.value = true;
  try {
    const res = await recipeApi.create({ ...form, ingredients: ings });
    ElMessage.success("发布成功");
    router.push(`/recipes/${res.data.id}`);
  } finally { submitting.value = false; }
}

function reset() { Object.assign(form, initial()); }
</script>

<style scoped>
.ing-list { display: flex; flex-direction: column; gap: 8px; }
.ing-row { display: flex; gap: 8px; align-items: center; }
</style>
