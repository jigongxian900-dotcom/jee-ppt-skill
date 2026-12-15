# Jee PPT

[**在线翻页 ↗**](https://jigongxian900-dotcom.github.io/jee-ppt-skill/)　[下载展览提案 ↓](https://jigongxian900-dotcom.github.io/jee-ppt-skill/fold/fold.pptx)　[下载末班车方案 ↓](https://jigongxian900-dotcom.github.io/jee-ppt-skill/night/night.pptx)　[安装](INSTALL.md)　[English](README.en.md)

[![一张纸的音量｜一条橘红色的风琴折纸像声波一样升起。打开六页作品。](docs/fold/page-1.jpg)](https://jigongxian900-dotcom.github.io/jee-ppt-skill/)

**给 AI Agent 用的演示设计技能。** 从提案主线、关键一页到整套 PowerPoint，交付之后，你还能改字、改图、改数据。

## 作品集

[01　一张纸的音量 ↗](https://jigongxian900-dotcom.github.io/jee-ppt-skill/)　互动展览 · 六页　　[02　末班车该等几分钟？ ↗](https://jigongxian900-dotcom.github.io/jee-ppt-skill/night/)　运营决策 · 五页

### 01　 一张纸的音量  /  互动展览提案

一支笔划过平纸，只有摩擦声。把纸折起来，就有了节奏。策展团队要回答一个问题：第一次到场的人，能不能自己做完一张节奏谱？

[![六米展桌的听、试、留三个体验段。](docs/fold/page-3.jpg)](https://jigongxian900-dotcom.github.io/jee-ppt-skill/#fold/3)

同一组折面贯穿整份提案：先是纸的结构，再是长桌上的操作示意。到了试展记录，**每一折代表一个人**。三组人数相同，先看哪一组做完得多，再追问没做完的人停在哪一步。

[<img alt="第 4 页，三行折纸计数图" src="docs/fold/page-4.jpg" width="49%">](https://jigongxian900-dotcom.github.io/jee-ppt-skill/#fold/4) [<img alt="第 5 页，19 位没有完成的观众停在何处" src="docs/fold/page-5.jpg" width="49%">](https://jigongxian900-dotcom.github.io/jee-ppt-skill/#fold/5)

[完整六页](https://jigongxian900-dotcom.github.io/jee-ppt-skill/) · [改数前后实渲](https://jigongxian900-dotcom.github.io/jee-ppt-skill/#proof) · [PowerPoint 原稿](docs/fold/fold.pptx) · [可复现源码](docs/fold/)

虚构展览，数据为模拟试展记录。六页均由 Windows PowerPoint 实渲。文件含 **79 个文本框、382 个原生形状、1 张带嵌入工作簿的原生图表**及逐页演讲备注，不含整页图片。

### 02　 末班车该等几分钟？  /  运营决策

[![N8 夜间接驳巴士，原定 23:00，提议 23:04 发车。](docs/night/page-1.jpg)](https://jigongxian900-dotcom.github.io/jee-ppt-skill/night/)

40 人从地铁口走到公交站。前四分钟，多接上 19 人；后六分钟，只多接上 5 人。有人刚刚赶上车，也有人已经等了很久。要不要让末班车再等一会儿？

[<img alt="23:04 累计到站 35 人，前四分钟新到 19 人。" src="docs/night/page-2.jpg" width="49%">](https://jigongxian900-dotcom.github.io/jee-ppt-skill/night/#night/2) [<img alt="每格是一座，45 座车在候选发车时间还剩 5 个座位。" src="docs/night/page-3.jpg" width="49%">](https://jigongxian900-dotcom.github.io/jee-ppt-skill/night/#night/3)

[完整五页](https://jigongxian900-dotcom.github.io/jee-ppt-skill/night/) · [原生标签改数实渲](https://jigongxian900-dotcom.github.io/jee-ppt-skill/night/#proof) · [PowerPoint 原稿](docs/night/night.pptx) · [可复现源码](docs/night/)

虚构线路，数据为模拟记录。第 2 页折线保留原生标签，把 23:04 的累计人数由 35 改为 31，**点和数字一起移动**。图外文案与其他页需要另算。第 4 页只算每一段开始时已经在场的乘客，等候时间是下限，不是总成本。

## 拿到《一张纸的音量》，先试这三处

| 在哪里 | 试一试 | 哪些要自己改 |
| :-- | :-- | :-- |
| 封面 | 选中一道折面，更改渐变色 | 每道折面独立，其他折面不变 |
| 第 4 页 | 给一个浅色符号上色 | 这是手工计数图，人数和比例要一起更新 |
| 第 5 页 | 右击圆环 → 编辑数据，将前两项从 9、6 改为 6、9 | 圆环跟随数据变化。图外数字、标题和结论须另改 |

照片和纹理可作为独立图片保留。图形能否拆开、图表能否编辑数据，取决于实际交付形式。[查看参考图重建记录](showcase/field-notes/README.md)

## 安装

适用于支持 SKILL.md 的 Agent。下面以 `.agents/skills` 为例；构建 PPTX 需要 Python 3.10+。

```sh
git clone --depth 1 https://github.com/jigongxian900-dotcom/jee-ppt-skill.git .agents/skills/jee-ppt
```

按[安装说明](INSTALL.md)在隔离环境配置依赖。打开新会话，给出材料、受众和希望听众做的决定：

> 用 $jee-ppt 把试展记录做成六页提案，给要决定是否增设展桌的馆长看。先给我看封面和数据最多的一页，再做完整 PPTX。保留可编辑图表和讲稿，说明哪些数字需要手工同步。

## 版本与资料

[0.119.2-public.1 公开范围](PUBLIC-RELEASE.md) · [技能说明](SKILL.md) · [版本记录](CHANGELOG.md) · [早期示例](showcase/jee-ppt/README.md)

页面为实际导出效果，字体与渲染依赖打开文件的设备。若使用第三方生图服务，提示词及上传的参考素材会交由该服务处理。历史素材和上游资料的署名、许可见各自说明。
