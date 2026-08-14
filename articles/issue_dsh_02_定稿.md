# DSH 一个进程跑不了两个 cordis session——mount-validate 冲突的坑

> 定稿。踩坑记录，非 bug 报告。分享给同样在 DSH 里做 cordis 派生 preset 的人。环境：DSH 0.1.0-rc.6。

## 起因：我想给 cordis preset 做个派生，做 mount-validate

我在 DSH 里写 agent preset，想从官方的 `cordis` preset 派生一个自己的，然后做 mount-validate（`agentPresets.standingKeyFor`）确认它真的能挂载。结果：

```
agent-presets: preset "x" failed to mount: failed to apply loader entry
tool-cordis (@deepseek-ai/dsh-tool-cordis): Host Cordis inspect provider "Service"
is already registered
```

## 坑：根因和报错对不上

我一开始以为是「某个 dynamic package 重复注册了」。报错信息还「好心」地提示我去 `cordis_stop` 某个 earlier dynamic package——但真正原因根本不是 dynamic package。

翻源码才明白：cordis preset 的 `tool-cordis` 注册的 inspect provider（Service / Event / Builtin / Tool / Slots / Theme）是 **process-global 单例**。同一进程里已经跑着一个 cordis session 时，第二个 cordis 型 session（或它的派生 preset 做 mount-validate）再挂载，就撞上了。

也就是说：**一个 DSH 进程里，同时只能有一个 cordis 型 session**。这个限制本身我可以接受，但报错信息把我往错误的方向引（让我去找一个根本不存在的 dynamic package 冲突），白白绕了一段。

## 绕过：派生 preset 改用 standard 基座

实测有效的做法：派生 preset 不用 `cordis` 做基座，改用 `standard`（不含 `tool-cordis`）。这样能正常 mount-validate，也能和跑着的 cordis session 并存。

代价是：如果你派生 preset 需要 cordis 的自反工具集（inspect / 动态插件实验），就不能走 standard 基座——那就只能接受「单 cordis session」的限制。

## 留给后来者

如果你在 DSH 里对 cordis 派生 preset 做 mount-validate，报「inspect provider already registered」，先别去查 dynamic package——想想这个进程里是不是已经跑着一个 cordis session 了。根因大概率是 tool-cordis 的 process-global 单例，不是你以为的重复注册。

至于这个限制值不值得改（inspect provider 能否改成 per-scope / 可叠加），我倾向值得——但这是给维护者的建议，不是我能下的判断。
