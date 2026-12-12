# 西桶包包 · 自制 dsh-pet 桌宠素材

基于 [dsh-pet](https://github.com/PC2005-cloud/dsh-pet) 的素材生成链，从零制作的第二只桌宠角色（pet pack）：Q版麻花辫小女孩。

> 原插件与官方素材见上游仓库，本仓库只包含自制角色的**配方与工具**。

## 内容

```
pack/nuhai-config.json     # pet pack 配置:动画槽位映射/人设/睡觉文案
scripts/run_pipeline.py    # 素材链沙盒兼容驱动(单进程顺序执行 step01~04)
scripts/fix_sleep_scale.py # 睡觉三段尺寸修复:统一缩放基准,防止睡姿被放大
scripts/encode_fixed.py    # 修复产物的 640x360 转码
桌宠/q版照片               # 角色绿幕参考图
桌宠/视频提示词-*.md       # 16 段动作的完整 AI 视频提示词(通用前缀+按秒分解)
桌宠/我的桌宠制作手册.md   # 全流程文档:参考图->视频->抠像->插件
```

## 流程概要

1. **参考图**:AI 图片生成纯绿幕 `#00FF00` 底的标准站立图（头顶 20%、脚底 85%）
2. **动作视频**:图生视频,按提示词配方逐段生成 10 秒绿幕视频（16 段:待机/走路/点击×2/进食/睡觉三段/拖拽/工作状态×4/碎碎念×2/转圈）
3. **素材链**:上游 `scripts/` 四步——水印填充(本角色无水印可跳过) → HSV 绿幕抠像 → 2160×1215 归一化 → 640×360 VP9-alpha 转码
4. **部署**:成品 webm 平铺到 `$DSH_HOME/dsh-pet/pet/<名>-animation/`，配置放 `pet/<名>-config.json`

## 踩坑记录

- **多进程被沙盒拦**:Windows 沙盒内 `ProcessPoolExecutor` 的命名管道被拒，`run_pipeline.py` 改单进程顺序执行
- **1080p 源撕裂**:抠像脚本硬编码 1280×720，源视频必须先统一缩放到 720p
- **睡姿放大**:归一化按各段首尾帧测「站立高度」，睡姿段首尾是蜷缩睡姿导致被放大 2.2 倍——`fix_sleep_scale.py` 以待机段为统一基准修复
- **pet pack 目录结构**:动画必须**平铺**在 `<名>-animation/` 根（不带 webm 子目录），与 `main-animation/webm/` 不同
- **中文名与 ffmpeg**:进程代码页非 UTF-8 时中文路径会 Illegal byte sequence，先用 ASCII 临时名处理

## 授权

- 代码:MIT
- 自制素材:自由使用
- 上游 dsh-pet 插件与其素材的授权见原仓库
