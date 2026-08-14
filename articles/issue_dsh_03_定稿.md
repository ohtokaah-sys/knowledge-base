# DSH preset 可以直接用相对路径引用本地插件，不用发 npm 包

> 定稿。这不是踩坑，是一个发现 + 建议。分享给同样在 DSH 里自建 preset 的人。环境：DSH 0.1.0-rc.6。

## 发现：preset 的 name 字段可以直接写相对路径

我一开始以为扩展 preset 必须「写一个薄 npm 包」再引用。实测发现，`agent.cordis.yml` 里行的 `name` 字段可以直接写**相对路径**引用本地 ESM 文件，loader 会按 preset 自身目录解析：

```yaml
- id: my-plugin
  name: ./plugins/my-plugin.mjs
```

插件模块只需 ESM 导出 `{ apply, inject, name }`：

```js
const name = 'my-plugin'
const inject = ['systemPrompt']
function apply(ctx) {
  ctx.effect(() => ctx.systemPrompt.section({ name: 'x:section', order: 50, text: '…' }))
}
export { apply, inject, name }
```

## 证据（翻了源码确认）

- `@deepseek-ai/dsh-agent-presets` 的 `PresetTree.import()`：`.` 开头的 specifier 走 `super.import(name)`，落到 `cordis-plugin-loader` 的 `EntryTree.import()` → `import(new URL(name, baseUrl).href)`。
- 插件模块形状：`unwrapExports()` 支持 default 或命名导出（`apply/inject/name`）。

## 为什么值得写下来

`editing-cordis-compositions` skill 目前只提「写一个薄 npm 包」来扩展 preset。但实测相对路径 + `.mjs` 是**更轻、更自包含**的路径——插件代码跟 preset 走，不依赖安装、不碰 node_modules。对「在自己用户根下自建 preset」的场景，这是更顺手的默认做法。

三个容易踩的细节，一并记下：

1. **用 `.mjs` 而不是 `.js`**：用户根目录通常没有 `package.json` 的 `"type":"module"`，`.js` 会被当成 CJS，`export` 直接报错。
2. **相对路径的基准**是 composition 文件所在目录（不是 cwd、不是 preset 根）。
3. **插件要导出 `apply`**（`inject` / `name` / `Config` 可选）。

## 建议

这个机制对「作者自建 preset」很顺，建议写进 skill 或 preset 创作文档。如果文档已经写了而我漏看了，那这条就当是我后知后觉——但至少实测确认了它可用。
