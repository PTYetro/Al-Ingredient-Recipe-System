# 智能食材菜谱系统

基于 YOLOv5 的智能食材识别与菜谱推荐桌面软件。项目由 Flask 后端、Vue 3 前端和 Electron 桌面壳组成，支持图片食材识别、按食材推荐菜谱、菜谱库、收藏、烹饪记录、数据面板、模型训练任务演示、数据集管理和模型管理。

## 当前形态

本项目已经接入 Electron：

- 桌面端启动后会先显示前端窗口。
- Electron 会自动检测并启动后端服务。
- 后端启动期间，前端会显示“正在启动服务，请稍等……”加载层。
- 后端就绪后加载层自动消失。
- 关闭桌面软件时，会同步关闭由 Electron 启动的后端进程。
- 右上角使用自定义悬浮窗口按钮，支持关闭、最小化到托盘、最大化/还原。
- 软件图标使用项目根目录的 `logo.ico`。

## 技术栈

| 模块 | 技术 |
| --- | --- |
| 桌面壳 | Electron |
| 前端 | Vue 3 + Vite + Element Plus + Pinia + Vue Router + ECharts |
| 后端 | Flask + Flask-CORS + Flask-SQLAlchemy |
| 数据库 | SQLite |
| 识别模型 | YOLOv5n ONNX + OpenCV DNN |
| 打包 | PyInstaller + electron-builder + Advanced Installer |

## 目录结构

```text
yolo-recipe-system/
├─ start.bat                  # 一键启动未打包项目
├─ README.md                  # 项目说明
├─ logo.ico                   # 软件图标
├─ backend/                   # Flask 后端源码与 backend.exe
│  ├─ app.py
│  ├─ config.py
│  ├─ models.py
│  ├─ seed.py
│  ├─ requirements.txt
│  ├─ backend.exe             # PyInstaller 打包后的后端程序
│  ├─ routes/
│  ├─ services/
│  └─ utils/
├─ frontend/                  # Vue + Electron 前端
│  ├─ electron/
│  │  ├─ main.cjs             # Electron 主进程，负责启动/关闭后端
│  │  └─ preload.cjs
│  ├─ public/
│  │  └─ favicon.ico
│  ├─ src/
│  ├─ dist/                   # npm run build 后生成
│  ├─ release/win-unpacked/   # electron-builder --dir 后生成
│  ├─ package.json
│  └─ vite.config.js
├─ data/                      # SQLite 数据库目录
├─ uploads/                   # 上传和识别结果图片目录
├─ weights/                   # YOLOv5n ONNX 权重
├─ datasets/                  # 数据集目录
└─ scripts/
   └─ package-backend.ps1     # 后端打包脚本
```

## 环境要求

源码运行需要：

- Windows 10/11 x64
- Node.js 18+，推荐 Node.js 20+
- npm
- 如需重新打包后端：Python 3.8+

如果只是运行已经生成好的 `backend/backend.exe`，用户电脑不需要安装 Python。

## 一键启动未打包项目

在项目根目录双击：

```text
start.bat
```

它会进入 `frontend` 目录并执行：

```bash
npm run electron:preview
```

这个命令会先构建前端，再启动 Electron。Electron 会自动拉起后端服务。

也可以手动执行：

```bash
cd E:\yolo-recipe-system\yolo-recipe-system\frontend
npm run electron:preview
```

## 演示账号

| 角色 | 用户名 | 密码 | 权限 |
| --- | --- | --- | --- |
| 管理员 | `admin` | `admin` | 全部功能 |
| 营养师 | `dietitian` | `123456` | 普通功能 + 发布菜谱 |
| 普通用户 | `alice` | `123456` | 识别、推荐、收藏、烹饪记录 |

## 主要功能

1. 食材识别：上传食材图片，YOLOv5 自动检测食材类别与位置。
2. 菜谱推荐：根据识别到的食材推荐匹配菜谱。
3. 菜谱库：浏览菜谱、查看详情、收藏、记录烹饪。
4. 发布菜谱：管理员和营养师可发布菜谱。
5. 数据面板：管理员查看统计图表。
6. 模型训练：管理员创建训练任务，系统展示训练任务状态。
7. 数据集管理：管理员维护数据集信息。
8. 模型管理：管理员维护模型版本和激活状态。

当前可识别的 COCO 食物类别包括：

```text
banana, apple, sandwich, orange, broccoli, carrot, hot dog, pizza, donut, cake
```

## 后端打包方式

如果修改了后端代码，先重新打包后端：

```bash
cd E:\yolo-recipe-system\yolo-recipe-system
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\package-backend.ps1
```

打包产物：

```text
backend\backend.exe
```

脚本会自动创建或复用 `.venv`，安装 `backend/requirements.txt`，然后使用 PyInstaller 生成 `backend.exe`。

## 前端桌面程序打包方式

后端打包完成后，再打包前端：

```bash
cd E:\yolo-recipe-system\yolo-recipe-system\frontend
npm run build
npx electron-builder --dir
```

打包产物：

```text
frontend\release\win-unpacked
```

运行 `win-unpacked` 中的主程序 `.exe` 即可测试桌面版。

## Advanced Installer 打包说明

使用 Advanced Installer 时，把下面目录里的全部内容原样加入安装目录：

```text
frontend\release\win-unpacked
```

不要只放主 `.exe`。Electron 程序依赖 `resources`、`locales`、`.dll`、`.pak` 等文件。

安装后的结构应类似：

```text
安装目录\
├─ 智能食材菜谱系统.exe
├─ resources\
│  ├─ app.asar
│  ├─ logo.ico
│  ├─ backend\
│  │  └─ backend.exe
│  ├─ data\
│  ├─ weights\
│  ├─ uploads\
│  └─ datasets\
├─ locales\
├─ chrome_100_percent.pak
├─ chrome_200_percent.pak
├─ ffmpeg.dll
├─ icudtl.dat
└─ 其他 Electron 运行文件
```

快捷方式指向安装目录根部的主程序 `.exe`，不要指向 `backend.exe`。

`win-unpacked` 文件夹本身可以改名。真正重要的是保留它内部的文件结构。

## 图标说明

项目根目录的 `logo.ico` 已用于：

- Electron 窗口图标
- 系统托盘图标
- electron-builder 生成的 Windows 程序图标
- 前端 favicon

如果更换图标，请替换根目录 `logo.ico`，并同步复制到：

```text
frontend\public\favicon.ico
```

然后重新执行前端打包。

## 常见问题

### 1. Electron 生产预览白屏

确认 `frontend/vite.config.js` 中包含：

```js
base: "./",
```

这是为了让 Electron 通过 `file://` 加载生产资源。

### 2. 登录时报 Network Error

生产版 Electron 不走 Vite 代理。前端已在 Electron 环境下自动请求：

```text
http://127.0.0.1:5010/api
```

请确认后端已启动，或查看前端启动时的服务加载层提示。

### 3. 上传识别后图片显示破图

生产版 Electron 下 `/uploads/...` 需要转换为后端完整地址。当前代码已在 `src/api/index.js` 中处理。

### 4. 关闭前端后 backend.exe 残留

当前 Electron 主进程已在退出时清理后端进程树和 5010 端口监听进程。如果仍有残留，请先确认运行的是重新打包后的最新前端。

### 5. 后端 exe 启动后一闪而过

通常是后端依赖没有被打进 exe。请重新执行：

```bash
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\package-backend.ps1
```

该脚本会使用项目 `.venv` 安装依赖并重新打包。

## 推荐打包顺序

```bash
# 1. 打包后端
cd E:\yolo-recipe-system\yolo-recipe-system
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\package-backend.ps1

# 2. 打包前端
cd E:\yolo-recipe-system\yolo-recipe-system\frontend
npm run build
npx electron-builder --dir

# 3. 用 Advanced Installer 打包 frontend\release\win-unpacked
```
