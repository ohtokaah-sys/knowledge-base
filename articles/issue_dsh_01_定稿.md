# 在 DSH 动态插件里用 `ctx.tools.guard`，踩了个「API 面不一致」的坑

> 定稿。这不是 bug 报告，是一段踩坑记录——分享给同样想在 DSH 里写工具守卫的人，少走我绕过的弯路。环境：DSH 0.1.0-rc.6。

## 起因：我想给工具加一道「可叠加」的守卫

我要在动态插件里注册一个 monotonic guard——多个守卫各自独立判定、谁都不遮蔽谁。看 Service catalog，`tools` 服务明明列着：

```
guard(guard: ToolGuard): () => void
```

源码和类型声明里也都有（`@deepseek-ai/dsh-tools` 的 `guard(guard) { ... }`）。`guard` 的语义正好是我要的：返回 string = deny，返回 undefined = 放行，多个 guard 可叠加——这恰好是「对抗链式 hook first-valid-wins」的机制。

于是我写了：

```js
return {
  inject: ['tools'],
  apply(ctx) {
    ctx.effect(() => ctx.tools.guard((exec) => undefined))
  },
}
```

## 坑：inject 成功，方法却不在

`cordis_run` 直接抛：

```
TypeError: ctx.tools.guard is not a function
```

有意思的是，`inject: ['tools']` 已经解析了（waitingFor 为空），说明 `ctx.tools` 这个对象是存在的——只是 `guard` 不在它上面。Service catalog 里声明了、源码里有、类型里有，但**注入到动态插件的那一面**没有它。

我不知道这是「named-service 注入面漏暴露了 guard」，还是「动态插件的注入面本来就和 Inspect catalog 不同步」。可能是我对注入面的理解有偏差，也可能是真的不一致——这点我拿不准，所以记录在此。

## 绕过：退到 waterfall 事件，实测可用

改用 `tools/pre-execute` waterfall 自己实现同样的语义：

```js
ctx.on('tools/pre-execute', async (exec, next) => {
  const reason = myReason(exec)          // string = deny
  if (reason !== undefined) return { kind: 'deny', reason }
  return next()                          // 放行/下传
})
```

这条路的语义和 `guard` 等价，能叠加、能 deny，实测跑通。代价是比 `guard` 这个专用入口啰嗦一点，但能用。

## 留给后来者

如果你也在动态插件里想用 `ctx.tools.guard` 报 `not a function`，先别怀疑自己的代码——退到 `tools/pre-execute` waterfall 就行，那条路是通的。至于 `guard` 为什么注入面没有，希望有更懂 DSH 注入机制的人能指正：到底是注入面的设计如此，还是 catalog 和注入面真的不同步。
