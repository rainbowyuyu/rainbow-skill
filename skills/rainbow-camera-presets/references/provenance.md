# 来源与检查边界

相机方法及插值参考 [Simran Sachdeva / simcraft](https://github.com/dotslashsimran/simcraft/tree/58224d131814572224537fb516b8c5d33dd5fa67/skills/video/perspective-illusion)，固定提交 `58224d131814572224537fb516b8c5d33dd5fa67`，上游目录 `skills/video/perspective-illusion`，保留 [MIT](../LICENSE)。原建筑镜头保持竖线，本包的六条产品镜头允许俯仰，不能互称同一实现。

本包提供纯 JavaScript 采样函数和数值检查；没有附带原作者素材或私人演示成片。`node assets/check-rigs.mjs` 对每条预设采样 2,401 点，检查有限值、闭环位置和尺度/时间契约，并输出有限差分速度误差。速度误差是报告量，不是带阈值的视觉质量判定。

检查不证明所有构图、碰撞、竖屏裁切或主观运动效果合格。新主体要重新适配参考点、取景宽度、字幕安全区，并实看关键帧与连续镜头。上游许可不代表对适配效果的背书。
