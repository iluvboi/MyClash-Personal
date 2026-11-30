# MyClash-Personal

个人定制的 MyClash Mihomo 脚本，基于 [AIsouler/MyClash](https://github.com/AIsouler/MyClash) 上游自动同步，并在生成时重新应用本仓库维护的个人补丁。

## FlClash 托管脚本地址

`https://raw.githubusercontent.com/iluvboi/MyClash-Personal/main/mihomoScript.js`

将上面的 Raw 地址填入 FlClash 的 Mihomo 脚本/托管脚本 URL。

## 个人定制内容

### 地区分组与图标

- 在上游地区分组基础上增加：韩国、加拿大、印度、德国、法国、澳大利亚、英国、VIP。
- 台湾地区旗帜显示为 🏝️，图标使用 `AsiaMap.svg`。
- VIP 地区组图标使用 `VIP.svg`。
- 其他上游地区分组及匹配逻辑原则上保持上游原样。

### AdBlock 广告规则

AdBlock 组使用以下两个规则提供者：

| 规则提供者 | 用途 | 来源 | 更新间隔 |
| --- | --- | --- | --- |
| `category-ads` | Mihomo geosite 广告域名规则 | [appshubcc/bett-rules](https://github.com/appshubcc/bett-rules)（`geo/geosite/category-ads.mrs`） | 由上游配置决定 |
| `adblockmihomo` | 217heidai/adblockfilters 的规则10（Mihomo MRS 版本） | [adblockmihomo.mrs](https://raw.githubusercontent.com/217heidai/adblockfilters/dist/adblockmihomo.mrs) | 8 小时 |

规则10通过 Mihomo 的 Rule Provider 机制在运行时下载，不是把 MRS 二进制规则文件直接提交到本仓库。脚本将 `adblockmihomo` 规则提供者加入 AdBlock 组，并添加对应的 `RULE-SET` 规则，使其匹配结果交由 `AdBlock` 策略处理。

规则10是 217heidai 项目提供的聚合规则集；其具体收录内容及上游来源以该项目当前发布版本为准。

注意：脚本中配置了规则提供者，不等于设备端已成功下载或正在命中规则。实际状态仍需在 Mihomo/Bettbox 的规则提供者状态、规则数量和连接日志中确认。

## 自动同步与发布

- GitHub Actions 每小时 UTC 第 17 分钟检查并同步上游 `main` 分支。
- 同步程序从上游获取最新 `mihomoScript.js`，然后自动重新应用本仓库维护的地区分组、台湾图标/旗帜及 AdBlock 规则补丁。
- 生成结果会进行补丁边界审计、JavaScript 语法检查、个人设置检查，以及普通模式和极简模式的 AdBlock 回归测试。
- 只有生成内容发生变化且检查全部通过时，才会自动提交更新后的 `mihomoScript.js` 和 `upstream.sha`。
- 如果上游代码结构变化导致补丁无法安全应用，或任何检查失败，工作流会停止，不会发布未经验证的生成结果。
- 可在 GitHub Actions 中手动运行同步工作流。

## 维护文件

- `scripts/sync.py`：定义如何从上游重新生成个人脚本及应用个人补丁。
- `mihomoScript.js`：生成后供 FlClash 使用的托管脚本。
- `upstream.sha`：最近一次成功生成所对应的上游提交 SHA。
- `Test/`：个人定制及上游回归测试。

上游： https://github.com/AIsouler/MyClash
