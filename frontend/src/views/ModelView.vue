<template>
  <div>
    <div class="page-header">
      <div>
        <h2 class="page-title">模型版本管理</h2>
        <div class="page-subtitle">登记训练产出的模型权重，可一键激活成线上检测模型</div>
      </div>
      <el-button type="success" @click="openCreate"><el-icon><Plus /></el-icon> 登记新模型</el-button>
    </div>

    <div class="section-card">
      <el-table :data="items" v-loading="loading" stripe style="width:100%">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="name" label="模型名称" min-width="200" />
        <el-table-column prop="weight_path" label="权重路径" min-width="240" show-overflow-tooltip />
        <el-table-column prop="map50" label="mAP@.5" width="100" />
        <el-table-column prop="note" label="备注" show-overflow-tooltip min-width="200" />
        <el-table-column label="状态" width="120">
          <template #default="{ row }">
            <el-tag v-if="row.is_active" type="success">使用中</el-tag>
            <el-tag v-else type="info">未激活</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180" />
        <el-table-column label="操作" width="180">
          <template #default="{ row }">
            <el-button text type="success" size="small" :disabled="row.is_active" @click="activate(row.id)">激活</el-button>
            <el-button text type="danger" size="small" :disabled="row.is_active" @click="remove(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="dialog" title="登记新模型" width="500px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="模型名称"><el-input v-model="form.name" placeholder="如 yolov5n_food_v2" /></el-form-item>
        <el-form-item label="权重路径"><el-input v-model="form.weight_path" placeholder="weights/xxx.onnx" /></el-form-item>
        <el-form-item label="mAP@.5"><el-input-number v-model="form.map50" :min="0" :max="1" :step="0.01" :precision="3" /></el-form-item>
        <el-form-item label="备注"><el-input v-model="form.note" type="textarea" rows="2" /></el-form-item>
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
import { modelApi } from "../api/modules";

const items = ref([]);
const loading = ref(false);
const dialog = ref(false);
const submitting = ref(false);
const form = reactive({ name: "", weight_path: "weights/yolov5n.onnx", map50: 0.5, note: "" });

async function load() {
  loading.value = true;
  try {
    const res = await modelApi.list();
    items.value = res.data.items;
  } finally { loading.value = false; }
}

function openCreate() {
  Object.assign(form, { name: "", weight_path: "weights/yolov5n.onnx", map50: 0.5, note: "" });
  dialog.value = true;
}

async function submit() {
  if (!form.name) { ElMessage.warning("请输入名称"); return; }
  submitting.value = true;
  try {
    await modelApi.create(form);
    ElMessage.success("已登记");
    dialog.value = false;
    load();
  } finally { submitting.value = false; }
}

async function activate(id) {
  await ElMessageBox.confirm("确定切换到该模型？", "提示", { type: "warning" }).catch(() => null);
  await modelApi.activate(id);
  ElMessage.success("已激活");
  load();
}

async function remove(id) {
  await ElMessageBox.confirm("确定删除该模型版本？", "提示", { type: "warning" }).catch(() => null);
  await modelApi.remove(id);
  ElMessage.success("已删除");
  load();
}

onMounted(load);
</script>
