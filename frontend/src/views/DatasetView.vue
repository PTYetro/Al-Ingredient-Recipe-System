<template>
  <div>
    <div class="page-header">
      <div>
        <h2 class="page-title">数据集管理</h2>
        <div class="page-subtitle">登记并维护用于模型训练的食材图像数据集</div>
      </div>
      <el-button type="success" @click="openCreate"><el-icon><Plus /></el-icon> 新增数据集</el-button>
    </div>

    <div class="section-card">
      <el-table :data="items" v-loading="loading" stripe style="width:100%">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="name" label="数据集名称" min-width="200" />
        <el-table-column prop="description" label="描述" min-width="300" show-overflow-tooltip />
        <el-table-column prop="image_count" label="图片数" width="100" />
        <el-table-column prop="class_count" label="类别数" width="100" />
        <el-table-column prop="source" label="来源" width="100" />
        <el-table-column prop="created_at" label="创建时间" width="180" />
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button text type="danger" size="small" @click="remove(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="dialog" title="新增数据集" width="500px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="名称"><el-input v-model="form.name" placeholder="如：food-50-zh" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" type="textarea" rows="2" /></el-form-item>
        <el-form-item label="图片数量"><el-input-number v-model="form.image_count" :min="0" /></el-form-item>
        <el-form-item label="类别数"><el-input-number v-model="form.class_count" :min="0" /></el-form-item>
        <el-form-item label="来源">
          <el-select v-model="form.source" style="width:100%">
            <el-option label="COCO 公开数据集" value="COCO" />
            <el-option label="Open Images" value="OpenImages" />
            <el-option label="自采" value="custom" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialog = false">取消</el-button>
        <el-button type="success" :loading="submitting" @click="submit">提交</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { datasetApi } from "../api/modules";

const items = ref([]);
const loading = ref(false);
const dialog = ref(false);
const submitting = ref(false);
const form = reactive({ name: "", description: "", image_count: 0, class_count: 0, source: "custom" });

async function load() {
  loading.value = true;
  try {
    const res = await datasetApi.list();
    items.value = res.data.items;
  } finally { loading.value = false; }
}

function openCreate() {
  Object.assign(form, { name: "", description: "", image_count: 0, class_count: 0, source: "custom" });
  dialog.value = true;
}

async function submit() {
  if (!form.name) { ElMessage.warning("请输入名称"); return; }
  submitting.value = true;
  try {
    await datasetApi.create(form);
    ElMessage.success("已创建");
    dialog.value = false;
    load();
  } finally { submitting.value = false; }
}

async function remove(id) {
  await ElMessageBox.confirm("确定删除该数据集？", "提示", { type: "warning" }).catch(() => null);
  await datasetApi.remove(id);
  ElMessage.success("已删除");
  load();
}

onMounted(load);
</script>
