# 本地实现与命令

运行入口：`python3 <skill>/scripts/clips.py <command>`。标准库负责数据、时间轴和校验；媒体命令需要 FFmpeg / FFprobe。所有 subprocess 使用参数数组，不把字幕或路径拼进 shell。

## 数据流

`doctor → ingest → context → [宿主模型读全文、比较选段] → compile → render → qa → gallery → release-check`

`ingest` 读取本地媒体与 SRT、VTT、Whisper JSON 或规范 JSON，保存媒体 SHA256、实际流信息、转录来源与时间偏移。不会调用远程服务。若输入字幕来自长原片，而本地媒体从原片第120秒开始，传 `--offset 120`，从所有字幕时间减去120；先提取相符范围，不能把明显不同源字幕强行套用。超出媒体范围、未知JSON结构、重叠字幕、无效时间必须修正，不以猜测补齐。

没有转录时，`transcribe --media ... --model-path /existing/model.pt --out ...` 使用已安装的 openai-whisper 和本地权重；不下载模型。该命令仅生成待校对转录，不生成经验证的字幕或说话人身份。没有依赖时继续检查已有字幕资产，不静默安装、不自动付费。

`context --project project.json --start 10 --end 50 --out context.json` 返回选段及前后默认15秒的字幕。它辅助模型读上下文，不替代全文覆盖或真实听审。全文地图及淘汰理由由模型据原始材料编写，不用关键词计数冒充剪辑判断。

`scan --media source.mp4 --start 10 --end 40 --step 3 --out scan/` 输出有源时间码的抽帧索引与切镜/静音/响度原始测量。默认按3秒抽帧；要看转场/微表情，应缩小范围、提高采样率，最多120张。测量中的时间以扫描窗口为零点，需加start回到源时间。抽帧和测量不能证明看过完整音画，也不自动识别人或情绪。

## 编辑计划

`compile --project project.json --plan edit-plan.json --out timeline.json`

计划结构见 [example-plan.json](../assets/example-plan.json)。源时间和输出时间均以秒表示；编译时将源边界四舍五入到目标帧格，记录真实采用的边界与整数帧数。累计时长只累加整数帧，字幕、画面、声音共用该映射。当前为单媒体多区间、正常速度、顺序拼接；不支持变速、B-roll叠加、双窗口、J/L剪辑或自动跟踪。

每个区间写 `why`；有内部跳剪写明 `join_reason`。反向重排需显式 `allow_reorder: true` 且说明原因；相同源区间不得重叠/重复，包括先用最精彩一句开场后原样再播一次。不同候选的语义去重仍由编辑负责。

`editorial` 包含观看理由、开场承诺、具体回报、可转述的发现或使用场景、上下文核验、至少两个不同开头及选择理由。缺字段会被程序拒绝；字段是否真实、有效仍须审阅，不以存在字段冒充语义门禁。

每段可指定 `crop: [x,y,width,height]`，单位为经旋转元数据处理后的源像素。必须符合输出比例且位于源画面内；默认 `fit` 保持比例加黑边。竖版人物片应先审看构图再填写 crop，不将居中裁切标作跟踪。会员既有竖版导读版式走专用制作流程，不套用此简化渲染器。

输出尺寸必须为偶数；`fps` 为1–60整数。源比例、旋转、非方像素会明确检查；异常旋转/非方像素要求先规范化，当前工具不猜坐标。裁切改变时只在明确镜头边界切换，不用稀疏坐标假造平滑追踪。

源音画流起点必须处于共同零点的1帧容差内，且最大允许20毫秒；所选范围不能超出任一流时长。否则明确拒绝，要求先按原有同步关系规范化并实际核验。不能分别清零有实质偏移的源音画，再用输出总时长一致来宣称同步。计划各级字段使用白名单，未支持的编辑要求会拒绝，不静默忽略；编译时重验修改后的字幕。

字幕可带 `translation`，输出同时间码中文主行、原文副行。完整 cue 跨切口默认拒绝，要求调整切点或先按真实音频重分句；不把整句话的字幕压进剩余半句。重叠字幕拒绝。工具不自动翻译、不按字数平均分配时间；翻译与断句由宿主模型/实际音频校对。

## 渲染和复用

本账号渲染声明 --scope public、member 或 internal。公开切片先按[制作前检查](../../produce-social-video/references/public-preflight.md)核对时间线旁的独立审查。internal 只作试验，不能通过 release-check。

`render --timeline timeline.json --out clip.mp4 [--burn-captions] [--reuse]`

逐源区间精确寻址并重新编码，统一分辨率/CFR、48kHz立体声音频；图像和音频按相同区间拼接。H.264/yuv420p、AAC，字幕默认交付SRT；`--burn-captions` 需要 libass，可用环境变量 `CLIPS_FFMPEG` / `CLIPS_FFPROBE` 选择二进制。无音频源拒绝本音画剪辑模式。没有音乐或TTS生成、遥测、上传、发布操作。

输出视频、SRT、ASS与receipt组成一组，不覆盖既有同名文件。`--reuse` 仅在计划内容hash、二进制版本、字幕模式与所有输出hash均匹配时复用。源hash每次核对；不依赖文件名/mtime认定一致。大型原片全量hash有成本，但避免把变更原片误作缓存。

ASS 将字幕中的反斜杠和花括号转为可显示字符，防止字幕文字注入 ASS 控制指令；滤镜使用受控临时文件名，支持空格和中文路径。默认白字、无底块、无阴影；具体字体与手机可读性还需看实际输出。

## 检查和发布状态

`qa --receipt clip.mp4.receipt.json --out qa.json`：核对产物hash、完整解码、尺寸/音视频时长和流起点；黑场/静音检测输出诊断，不能单凭它判定内容失败或听审通过。容差为2帧且最大67毫秒，低帧率不会放宽至秒级；它不代表真实口型/字幕同步已验证。

`gallery --receipts clip.mp4.receipt.json ... --out preview.html`：生成相对路径、原生video控件的本地预览，保留源时间码与选段理由；不自动开浏览器。

`release-check --receipt ... --qa qa.json --review review.json`：核对实际产物、时间轴和QA绑定，要求完整实听、连续全片观看、原意/上下文、字幕、构图和观看回报的独立评审记录。格式见 [review-template.json](../assets/review-template.json)。缺项返回非零，不能用 `approved: true` 替代。程序只能校验记录与文件绑定，不能证明人真的看过、听过，也不是防篡改签名。此命令不发布任何内容。

测试：`python3 -m unittest discover -s <skill>/tests -v`。测试媒体为合成测试信号，只验证管线，不证明真实访谈的观看价值。
