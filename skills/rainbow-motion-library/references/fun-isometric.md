# 等距物件怎么用

先找观众需要看清的动作。合上时要听见什么？指针越过的是哪条线？纸出来以后，上面出现了什么？把物件换成本片的夹具、仪表或打印口也可以，保住使人读懂动作的参照。若一张实物照片已经说清位置，一条曲线已经说清趋势，就直接用它们。

## 在库里找样片

用 `fun-isometric` 检索。下面三条 v01 已经用户评审，共用一份源包。时间轴从 F0 起，原速为 60 fps，每段 3 秒。

| 想让人看到什么 | 库中条目 | 可以动哪一层 |
| --- | --- | --- |
| 两件东西何时接触 | 场记板拍合 `fun-isometric-clapper-v01` | F50 开板，F84 拍合（1.40 秒）。`arm` 绕铆钉转，`board` 在接触后回弹。把切镜或声音的瞬态峰值放在接触那一刻。 |
| 指针为什么越过目标又回来 | 罗盘越位归北 `fun-isometric-compass-v01` | 外圈先转，指针随后越过固定的北向刻度，再摆回，F126 归位。`bezelTurn` 和 `needleTurn` 分别控制两者。保留固定刻度，改动领先量或回摆幅度后再看一次。 |
| 一个结果从哪里出现 | 拍立得吐出山景 `fun-isometric-instant-camera-v01` | F59 可见相纸，F94 能看清整张照片。`outlet` 固定槽口，`filmTravel` 带动 `print`。可将相纸内的图形换成本片要揭示的结果。 |

## 导出、定位、取帧

在当前项目目录打开 PowerShell，将 `MOTION_LIBRARY_ROOT` 环境变量设为已安装的虹鱼动效库根目录。用下面的命令将样例导出到本项目的一个新目录。三条共用的离线播放器在 `source/index.html`；点动作名直接停在关键帧，选中滑条后用左右键逐帧看。

```powershell
$library = (Resolve-Path -LiteralPath $env:MOTION_LIBRARY_ROOT).Path
$take = Join-Path (Get-Location) 'work/iso-camera-v01'
python -X utf8 (Join-Path $library 'app/library.py') export fun-isometric-instant-camera-v01 $take
if ($LASTEXITCODE -ne 0) { throw 'Library export failed' }
$entry = Get-Content -Raw -Encoding utf8 -LiteralPath (Join-Path $take 'entry.json') | ConvertFrom-Json
$video = Join-Path $library $entry.media.path
$overlay = Join-Path $take 'source/overlays/instant-camera.webm'
```

`$video` 是有底色的 MP4，适合在演示文稿中直接播放。透明叠加用 `$overlay`。封面或静态讲义可从透明片按帧号取 PNG，保留背景透明度。以下输出 F94：

```powershell
ffmpeg -hide_banner -loglevel error -n -c:v libvpx-vp9 -i $overlay -vf 'select=eq(n\,94)' -frames:v 1 -pix_fmt rgba -update 1 (Join-Path $take 'photo-f094.png')
```

改画法或要大尺寸静帧时，编辑导出副本的 `source/icons.ts`（图层、支点、遮罩、关键帧）或 `source/studio.json`（色板）。按源包 `source/README.md` 说明重建页面和素材；已安装的 `fun-isometric` 还提供 `fi frame`，可在目标像素尺寸直接出图。重排节奏后在新素材上重新找接触或揭示帧，原版帧号只适用于原时序。来源与许可随源包保留。[fun-isometric 原项目](https://github.com/kelvinkn17/skills/tree/main/skills/fun-isometric)

## 画一个本片才有的物件

原物件不合题时，把「谁固定、谁先动、观众要在哪一刻看懂」交给 `fun-isometric`。例如给装配章节写这样一句：

> 用 fun-isometric 画这台试验夹具。按装配图确定铰点，底座固定，上钳口绕轴压下。保住钳口与试样的接触面，碰上的瞬间停一下，留给讲者指认。强调色只放在活动件上，另取接触帧作组会讲义。

在项目副本中改支点、图层和动作。用 `fi sheet` 看动作全程，用 `fi frame` 看关键一帧，再用 `fi check` 查层级、越界与循环接缝。按实际装配图核对接触位置；涉及夹紧力时，从另行给出的数据读取。

## 换到另一种媒介

- **放进视频**　先在本片主体上试一遍动作。比如试验夹具闭合时，把铰点和接触面留在镜头里，剪在两面刚碰到的那帧。原速场记板的 F84 对应 30 fps 成片的 F42。若镜头里已经能看到接触，沿用原物件即可。
- **截成封面**　先问标题要让人认出动作还是结果。相纸露出一点能说明出口位置，露出整张才看得清结果。裁切保留槽口与纸边，在长边 160 px 下连同标题一起看。
- **用于现场讲述**　讲到动作时再触发，结果出现后停住，给讲者留出指认和回答的时间。PDF 或不能播放视频的场合用能独立回答同一问题的静帧；过程依赖先后时，并列两帧并留着同一参照。
- **用于科研图**　等距画法适合交代装置摆放、操作方向或剖面位置。涉及角度、时间、幅值时，从实验或仿真序列驱动图形，并注明来源和单位；示意面板在图注标明。罗盘原片的回摆来自美术关键帧，仅凭它无法给出阻尼比。
