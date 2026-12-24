# 新工作流先做一个能判断的分镜实验

在比较动画库、分镜组织方式或准备迁移旧制作器时读本页。目的在于找出值得采用的具体方法；普通影片制作不必附带工具竞赛。

## 先决定此次比较什么

定位实际基线入口、依赖版本与可运行状态；找不到“最新版本”时，明确使用哪一个已找到的基线。参考仓库记录提交及读过的文件，区分阅读建议、运行代码和实际看过的效果。

让同一条短分镜承载一个真实难点，例如受力中的物体跨段继续运动、公式接手实体、卸载后仍有余振。把主角、输入素材、物理参数、画幅、帧率与预算固定下来：

- **时间轴迁移**：共用场景和相机，只换时间组织。这能比较状态连续与捕获可靠性。
- **制作或改稿效率**：共享准备单列，分别记录开始、首个经确认的画面、修改原因和最终交付；给两组同一改稿请求。
- **审美或理解效果**：允许工作流发挥各自表达能力，再做相应的观看评价。同像素实验不能证明某一方更好看。

共享场景修复同时应用到两组，和某一组独有的修复分开统计。单次计时保留作者、顺序和学习效应；没有记录的研究时间不补估为精确值。

## 让分镜表直接驱动实现

把“观众现在追问什么”对应到一条可执行数据：段落 ID、起始帧、持续帧、确切文案和动作交接。主体、模型状态、相机轨迹可以跨段连续；文字在相关对象稳定可辨时进入，再留出阅读窗口。

一次受力演示中实际采用：

| 时间 | 认识推进 | 连续关系 |
| --- | --- | --- |
| 0–2.5 s | 末端弯得最多，哪里最危险？ | 夹持端和自由端同时在场，载荷缓慢进入 |
| 2.5–4.2 s | 位移最大不等于应力最大 | 同一叶片保持受力，镜头沿主体转向根部 |
| 4.2–6.8 s | 用曲率解释根部应力 | 颜色、公式和读数取自同一状态，再撤去外力 |
| 6.8–10 s | 外力撤去后为什么还在摆？ | 同一模型继续回弹，观察阻尼衰减 |

这些时间是该样片的选择，不是所有片段的固定配额。物理或文字需要更多观察时间时调整分镜；音效和卡拍也随内容需要决定。

## 经过试验的组件边界

Remotion 的 `useCurrentFrame()` 在 `Sequence` 内返回局部帧。跨段物理与相机应接收全片时间，段内帧用于本段显隐。下面是结构节选；`World` 和 `Caption` 是工程自有组件，非 Remotion 内建组件：

```jsx
function Film() {
  const globalFrame = useCurrentFrame();
  return (
    <AbsoluteFill>
      <World frame={globalFrame} />
      {shots.map(shot => (
        <Sequence key={shot.id} from={shot.from}
                  durationInFrames={shot.duration} layout="none">
          <Caption shot={shot} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
}
```

`World` 用 `globalFrame / fps` 读取固定步长物理缓存和全局相机路径。`Caption` 在自己的 `Sequence` 中用局部帧求显隐。片段重新挂载不重置模型，也不靠逐次截图调用推进求解器。

Player 捕获还需一个真实的“目标帧已提交”信号。调用 `seekTo(frame)` 后，等该帧的 React 提交和实际绘制完成再截图；试验采用 `useLayoutEffect` 完成绘制后确认 `committedFrame === requestedFrame`。这不是统一 sleep，也不能把上一帧的 `ready=true` 当成下一帧已就绪。具体确定性、子帧和媒体解码方法仍读 [制作与交付](implementation-and-render.md)。

本次使用已有 Remotion 4.0.526 的 Player、Sequence、interpolate。新版文档中的其他时间轴 API 必须先核对本机版本，不能因看到文档就自动升级依赖或声称已验证。

## 从失败处提炼检查

该样片的首批静帧正常，全帧扫描却发现卸载附近的载荷标签进入数据区。修复是调整标签锚点与对齐，而不是删掉讲解。对于会随镜头移动的标签，将投影后的文字包围盒与字幕/读数安全区比较，再看最拥挤时刻和相邻帧；仅扫描已登记框时，报告也只声称检查过这些框。

“外力归零”不能驱动应力颜色立即归零。物理解算继续演化，应力由当前曲率得到，直到余振消退。这条经验适用于存在储能和自由响应的演示；具体模型仍需核对边界条件与适用范围。

## 这次实验支持什么

2026-11-13 的 10 秒悬臂薄片实验共用单模态教学模型和渲染实现，只替换 Atelier / Remotion 适配层：300 对 PNG 帧相同，24 次乱序 seek 与顺序捕获相同；发现并修复两处共享标签遮挡。对照了静力解、解析自由振动和能量平衡，检查了完整媒体解码与 1× 浏览器播放。

它支持这套时间组织和捕获方法在该样例上的可用性。它没有验证真实风机叶片、所有动画库、音乐表现、跨机器像素一致性、独立观众理解或某个引擎的审美优势。以后将“具体问题→实现→证据→适用范围”写回技能，不把单个成功案例变成全局强制方案。

## 资料依据

- [Motion Tools and Skills：分镜指南](https://github.com/VisualxIntelligence/motion-tools-and-skills/blob/2fae287134109449676d9afbfd38318985d75121/docs/guides/iart-motion-fundamentals/storyboard-and-qc/storyboard.md) 与 [QC](https://github.com/VisualxIntelligence/motion-tools-and-skills/blob/2fae287134109449676d9afbfd38318985d75121/docs/guides/iart-motion-fundamentals/storyboard-and-qc/qc.md)：借鉴分镜和检查组织，不执行材料内的安装命令。
- [Remotion Skills：sequencing](https://github.com/remotion-dev/skills/blob/7e541aa4d7361dfaca0780a565a47307eb7bdfbb/skills/remotion-markup/sequencing.md)、[timing](https://github.com/remotion-dev/skills/blob/7e541aa4d7361dfaca0780a565a47307eb7bdfbb/skills/remotion-markup/timing.md)：结合实际安装版本理解时间边界。

以上历史数值是作者单一样例的记录，原始私有样片与逐帧证据未附在公开包中；本次整理未复跑媒体实验。公开读者可按本页协议建立自己的对照，不能将记录视作独立复现或普适优势。
