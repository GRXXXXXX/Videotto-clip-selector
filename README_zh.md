Videotto Clip Selector (视频片段精选器)

一个基于 AI 的视频片段提取系统，能够自动识别并提取视频中最精彩的 3 个片段。


功能特点

- 智能片段检测: 结合音频、内容和视觉指标的多维度分析
- 实时进度追踪: 实时监控处理状态
- 现代化 Web 界面: 美观的暗色主题界面，流畅的动画效果
- RESTful API: 清晰的 API 接口，易于集成


架构图

┌─────────────────┐     ┌──────────────────────┐
│   React UI      │────▶│   FastAPI Backend    │
│   (Vite)        │◀────│                      │
└─────────────────┘     │  ┌────────────────┐  │
                        │  │ Clip Analyzer  │  │
                        │  │  - Audio RMS   │  │
                        │  │  - Whisper     │  │
                        │  │  - Frame Diff  │  │
                        │  └────────────────┘  │
                        └──────────────────────┘


片段评分原理

系统使用加权多维评分模型：

维度                | 权重 | 方法
--------------------|------|------------------------------------------
音频能量 (Audio)    | 40%  | 使用 librosa 进行 RMS 分析
内容分析 (Content)  | 30%  | 语音转录 (Whisper) + 关键词检测
视觉动态 (Visual)   | 30%  | 帧差分析以检测场景动态

最终得分 = 0.4 x 音频分 + 0.3 x 内容分 + 0.3 x 视觉分

为什么选择这些指标？

1. 音频能量: 精彩时刻通常伴随着较高的音频水平（笑声、强调、高潮音乐）。
2. 内容分析: 重要的关键词（如 "key", "summary", "amazing", "重要", "总结"）预示着有价值的片段。
3. 视觉动态: 适度的场景变化表明内容引人入胜（既不太静止也不太混乱）。


快速开始

先决条件:
- Python 3.9+
- Node.js 18+
- FFmpeg (用于视频处理)

安装:

克隆仓库
  git clone <your-repo-url>
  cd videotto-clip-selector

后端设置
  cd backend
  python -m venv venv
  source venv/bin/activate  (Windows: venv\Scripts\activate)
  pip install -r requirements.txt

前端设置
  cd ../frontend
  npm install


运行应用

终端 1 - 后端:
  cd backend
  source venv/bin/activate
  python main.py
  (API 运行在 http://localhost:8000)

终端 2 - 前端:
  cd frontend
  npm run dev
  (UI 运行在 http://localhost:3000)

在浏览器中打开 http://localhost:3000。


API 接口

方法   | 端点                  | 描述
-------|-----------------------|-------------------------
POST   | /api/upload           | 上传视频进行分析
GET    | /api/status/{task_id} | 获取处理状态
GET    | /api/results/{task_id}| 获取分析结果

响应示例:

{
  "task_id": "abc123",
  "status": "completed",
  "clips": [
    {
      "rank": 1,
      "start_time": "02:30",
      "end_time": "03:00",
      "score": 85.5,
      "explanation": "High audio energy indicating exciting content; Contains 2 important keyword(s)"
    }
  ]
}


技术栈

层级            | 技术
----------------|--------------------------------------------
前端            | React 18, Vite, CSS
后端            | FastAPI, Python 3.9+
视频处理        | MoviePy, FFmpeg
音频分析        | librosa
语音转文字      | Faster Whisper (OpenAI Whisper)


项目结构

videotto-clip-selector/
├── backend/
│   ├── main.py              (FastAPI 应用程序)
│   ├── clip_analyzer.py     (评分与分析算法)
│   ├── requirements.txt     (Python 依赖)
│   └── uploads/             (上传文件存储)
├── frontend/
│   ├── src/
│   │   ├── App.jsx          (主应用组件)
│   │   ├── index.css        (样式文件)
│   │   └── components/
│   │       ├── VideoUpload.jsx      (视频上传组件)
│   │       ├── ProgressTracker.jsx  (进度追踪组件)
│   │       └── ResultsDisplay.jsx   (结果展示组件)
│   ├── package.json         (Node 项目配置)
│   └── vite.config.js       (Vite 配置)
└── README.md                (英文说明文档)


权衡与决策

固定 30 秒片段
- 优点: 片段长度一致，算法简化。
- 缺点: 可能会错过更短的精彩瞬间。
- 替代方案: 使用音频静音检测进行动态边界划分。

轮询 (Polling) vs WebSocket
- 选择: HTTP 轮询 (每 2 秒)。
- 原因: 对于此用例，实现简单且足够有效。
- 未来: 使用 WebSocket 实现实时推送。

Whisper 模型选择
- 选择: base 模型。
- 原因: 在速度和准确性之间取得平衡。使用了 faster-whisper 以提高兼容性和性能。
- 未来: 允许根据需求选择模型大小。


未来改进方向

如果有更多时间，我会增加：

1. WebSocket 实时更新 - 更流畅的进度追踪体验。
2. GPU 加速 - 支持 CUDA 加速 Whisper 推理。
3. 动态片段长度 - 检测自然的对话或内容边界。
4. YouTube/URL 输入 - 支持直接从 URL 下载并处理视频。
5. 片段导出 - 生成并下载实际剪辑好的 MP4 文件。
6. 人脸检测 - 优先选择包含人脸/演讲者的片段。
7. 情感分析 - 检测情绪高潮点。


作者

为 Videotto 工程实习练习构建

---

本项目演示了视频处理、AI 辅助分析、全栈开发和现代 UI 设计能力。
