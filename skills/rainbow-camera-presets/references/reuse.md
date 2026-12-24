# 接入与适配

```js
import {presetRig} from './camera-library.mjs';
const sample = presetRig('04-crane', {
  center: [0, .10, 0], // 模型显示中心；默认与翼板演示一致
  unit: 1,            // 按特征尺寸等比例缩放；不是网格缩放
  duration: 12        // 整条路径拉长到 12 秒
});
const s = sample(seconds);
camera.position.fromArray(s.position);
camera.up.set(0, 1, 0);
camera.lookAt(...s.target);
camera.fov = 2 * Math.atan(Math.tan(s.hfov*Math.PI/360)/aspect)*180/Math.PI;
camera.updateProjectionMatrix();
```

坐标以 Y 向上、镜头朝向目标为准。返回的 `hfov` 是水平视角；Three.js `camera.fov` 为竖直视角，必须按实际宽高比转换。`center` 为取景中心；`unit` 同时缩放相机距离、目标偏移和取景宽度。默认参考翼板长约 0.91 m，概念单位为 1 m。

键数组为 `[秒, targetX, targetY, targetZ, 焦平面宽度, 水平FOV度, yaw度, pitch度]`。自定义路径可调用 `createRig(keys, options)`。时间严格递增，宽度和 FOV 为正；路径不自动避障。不要跨越 ±180° 直接插值，先展开角度。默认首尾零速度、同构图闭环；用于整片时可按剪辑入口/出口重写端点切线，避免每段都回到起点。

`03`、`04` 的近景坐标按翼根选择，换模型后需要对齐实际零件的世界坐标。`06` 的效果还依赖前后静态陈列的物件；单独复制相机不能凭空产生视差层次。镜头选择和场景布局是两件互相配合的事。

横屏样例不能简单裁成竖屏。竖屏先用主体投影包围框重新求宽度与取景中心，再看近景是否越界。局部特写允许有意裁去其他部分，但主体/字幕不应无意遮挡。

`node assets/check-rigs.mjs` 检查有限输出、循环端点、时间与尺度变换。它不替代渲染构图、碰撞或视觉审查。首末速度匹配并不意味着整段运动的加速度无限光滑。
