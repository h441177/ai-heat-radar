# AI 热度雷达

一个手机端优先的 AI 热点新闻聚合页面，英文新闻标题和摘要会翻译为中文。

## 本地预览

直接双击 `index.html` 即可查看，或启动一个本地静态服务器：

```powershell
python -m http.server 8080 --directory "C:\Users\Administrator\Documents\ChatGPT\AI相关热度信息"
```

然后在浏览器打开 `http://localhost:8080`。同一局域网内的手机也可以访问电脑 IP，例如 `http://192.168.1.10:8080`。

## 数据文件

页面从 `data/news.js` 读取数据，结构如下：

```js
window.AI_NEWS_DATA = {
  updatedAt: "2026-12-01T09:00:00+08:00",
  items: [
    {
      id: "唯一标识",
      title: "标题",
      summary: "摘要",
      url: "原文链接",
      source: "来源",
      publishedAt: "发布时间",
      category: "分类",
      language: "zh",
      heat: 98,
      tags: ["标签"]
    }
  ]
};
```

分类建议使用：`大模型`、`芯片算力`、`AI 应用`、`机器人`、`安全治理`、`其他`。

## 手动合并新数据

准备一个 JSON 文件，例如 `incoming.json`，内容为新闻对象数组，然后运行：

```powershell
python scripts/update_news.py incoming.json
```

脚本会按 URL 或 ID 去重、按热度排序，并限制条目数量。

## 中文翻译

英文新闻的中文标题和摘要保存在 `scripts/zh_translations.json`，按新闻 ID 匹配后更新数据：

```powershell
python scripts/apply_translations.py
```

## 部署

这是一个纯静态站点，可以直接部署到 GitHub Pages、Vercel、Netlify、Cloudflare Pages 或任意静态文件服务器。部署时上传 `index.html`、`styles.css`、`app.js` 和 `data/` 目录即可。
