<p align="center"><img src="docs/assets/mark.svg" width="84" alt="Gamer Agent"></p>

<h1 align="center">Gamer Agent</h1>
<p align="center"><strong>能否把复杂任务变得足够简单，让今天的模型胜任？</strong></p>
<p align="center">让任务适配模型。系统二负责规划，系统一负责执行，共享计划、事实和经验。</p>

<p align="center">
<a href="paper/Gamer-Agent.zh-CN.pdf"><strong>阅读论文</strong></a> ·
<a href="#快速开始">运行演示</a> ·
<a href="docs/architecture.md">架构详解</a> ·
<a href="paper/method.md">实验设计</a> ·
<a href="README.md">English</a>
</p>

![港口动画。第一艘船申报四箱，浅滩限载两箱。第二艘船补上三箱，灯塔恰好收到五箱。](docs/assets/tidal-cargo.gif)

**船长答应运四箱货，开船才发现只装了两箱。这时，需要重新制定计划吗？**

灯塔要收五箱。看过装船回执，执行者就知道下一艘船该运三箱。只要它有权决定装载量，就能当场修正。如果变化超出了原有权限，它还得知道什么时候停手，把问题交回去。

这就是 Gamer Agent 研究的分工。**系统二**决定目标、取舍和授权范围。**系统一**根据当前事实执行，必要时中断操作、请求重新判断。两者看到同一个版本的计划、局势、已选经验和最近一笔回执。

## 快速开始

在仓库根目录运行以下命令。只需要 **Node.js 22 或更高版本**，离线演示没有第三方运行依赖，也不需要密钥。

```sh
npm run demo       # 跑两个环境，重放三段轨迹
npm test           # 检查运行时、示例和模型接口
npm run verify     # 重新生成并核对确定性实验结果
```

第一条命令会在同一局面下跑两次货运，再演示一次任务中断和恢复。演示使用确定性决策函数。要让真实模型接手这两个角色，可以看[模型接入示例](docs/models.md)。

## 每单都成功，为什么任务还会失败？

![左右对照。按申报数补运，最终只有三箱。按实际装载量补运，五箱全部送达。](docs/assets/compare.gif)

两边的工具调用都成功了，两艘船也都开出去了。可左边按申报数量计算，第二艘船只补了一箱。右边看到了实装数量，补了三箱。只有在回合末核对**实际送达量**，才能区分两者。

我们还做了一个对照。即使回执没有实装数量，只要执行者能从在途清单查到同一个事实，也能把全部合约做对。

## 临时任务结束后，还记得原来要做什么吗？

![信号中继。前六步发往 B，第七步转入救援，第十步恢复正常，继续发往 B。](docs/assets/relay.gif)

开局只公布一次常规目的地。第 7 步，救援警报响起。第 10 步，警报解除。系统二保留了**被暂停的目标和恢复条件**，可以接回原任务。

把下面这段代码放到仓库根目录的 JavaScript 模块里，就能看到每次计划变化。

```js
import { runEpisode, replay } from './src/index.mjs';
import { relayCase, signalRelay } from './examples/signal-relay/index.mjs';

const { trace, result } = await runEpisode(relayCase());
console.log(result);  // { won: true, errors: 0, failedReturn: false }

for (const event of trace.filter(e => e.type === 'plan')) {
  console.log(event.plan.revision, event.plan.stage);
}
await replay(trace, signalRelay());  // 在全新沙盒中逐条核对事件
```

## 系统一什么时候需要再问系统二？

<p align="center"><img src="paper/figures/calendar.svg" width="820" alt="三次规划机会下，固定排程最优解为 2/120，按信号变化重审为 120/120。"></p>

在 24 步的中继任务里，**把三次规划用在恰当的时点**，能够达到每步都规划的效果。我们同时计算了不同预算下最好的固定排程，允许任意不等间隔。推导见[计时报告附录 A](paper/Timing-Report.pdf)，每种预算都有[可核验的最优排程样例](evaluation/frontier.json)。

| 信号及时到达，共 120 个场景 | 每局规划次数 | 全程正确 |
|---|---:|---:|
| 每步都规划 | 24 | 120 / 120 |
| 最优的三次固定排程 | 3 | 2 / 120 |
| 信号变化时重审，丢失原目的地 | 3 | 60 / 120 |
| 信号变化时重审，保留原目的地 | 3 | **120 / 120** |
| 开局直接授权两种条件分支 | 1 | **120 / 120** |

最后一组的执行者有更大的权限。最优固定排程由独立算法求出。**警报一旦晚到一步，所有参测中继策略的全程正确率都降为零。** 再频繁地规划，也补不回还没收到的信号。

这些对照使用有限场景和确定性决策函数。规划调用次数不能直接换算成模型速度、费用或智能水平。

## 换个任务，哪些东西还能复用？

排班时，前两班重复选了同一个人，后两班怎么换都没用。数据转换中，前两步的类型不匹配，重试后两步同样无济于事。**让工具说清第一处冲突出在哪里**，执行者就能跳过一整批无效方案。

![四个班次的例子。指出冲突位置后，提交次数从五次降为两次。逐步核验只需填五项。](paper/figures/prefix.svg)

只看四步任务中有解的输入，工具多给出一个冲突位置，排班平均少提交 **32.9%**，数据转换少提交 **58.1%**。所有答案都与独立穷举结果一致。第一单就能做对时，这个改动不会省下提交次数。这里测的是确定性程序的工具交互。

```sh
node evaluation/interfaces.mjs --runtime   # 用同一个控制器跑完 135,648 次
```

[实验代码](evaluation/interfaces.mjs) · [全部计数](evaluation/interfaces.json) · [实验假设](paper/method.md)

## 架构一览

![系统二修订计划，系统一选择操作，适配器验证、执行并报告事实。](paper/figures/architecture.svg)

| 模块 | 职责 |
|---|---|
| [运行时](src/core/agent.mjs) | 串行调用环境，记录操作和结果 |
| [目标板](src/core/plan.mjs) | 管理目标身份、修订版本、暂停与恢复 |
| [经验本](src/memory/notebook.mjs) | 保存带来源的经验，让两个系统使用相同的选定条目 |
| [轨迹回放](src/core/replay.mjs) | 在确定性沙盒中定位第一次出现差异的事件 |
| [模型接口](src/providers/chat.mjs) | 分别为两个角色接入模型或普通函数 |

[接入新环境](docs/adapters.md) · [查看完整决策时序](docs/architecture.md) · [接入真实模型](docs/models.md)

## 真实模型和实机给出的答案

一组历史实验里，改成按人选项后，能执行的命令从 **1/24** 增至 **24/24**，但没有一单达到最优。另一组实验里，低思考执行者拿到按时间复盘的经验，最优选择从 **130/384** 提升到 **327/384**，首次使用的成本也增加了。[论文第 3 节](paper/Gamer-Agent.zh-CN.pdf) 分开看合法性、决策质量和成本。

这套设计来自长期游戏项目。在一次历史部署的 **352 个完整回合**里，有 **87 个回合**无需重新调用规划器就完成了操作，另有 **47 个回合**在执行中重新讨论了计划。这段经历包含人工指导与版本变化。我们只公开[匿名汇总](evaluation/field.json)，用来说明为什么需要这两种路径。

我们还找回了[三份早期单 Agent 实机记录](paper/README.md)。连续两笔常规命令的中位间隔，旧 Harness 为 **18.22 秒**，后期双系统为 **4.17 秒**。旧版间隔中有 61.4% 的总时间花在第二次工具调用上。工具也换过，不能把全部提速归功于架构。[计时报告图 4–6](paper/Timing-Report.pdf) 分别核对了命令量、工具耗时和长局表现。

仓库中的两个示例均为原创。专用游戏接入、商业游戏素材、个人对话、实机记录原文和领域攻略都留在私有项目中。

- [中文论文](paper/Gamer-Agent.zh-CN.pdf) · [英文论文](paper/Gamer-Agent.pdf) · [中文原稿](paper/manuscript.zh-CN.md)
- [实验设计与复算方法](paper/method.md) · [2,900 次控制器记录](evaluation/cases.jsonl) · [复现说明](paper/README.md)
- [运行边界](SECURITY.md)和[贡献说明](CONTRIBUTING.md)

**候选发布版** · 当前供本地审阅。开源许可和公开发布尚未确定。
