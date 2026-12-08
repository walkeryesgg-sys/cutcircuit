# 四平台上传与填表：等待手动发布

仅在用户要求上传/暂存视频时使用。本模式支持视频号、抖音、B站、小红书的**网页上传流程**；不是自动公开发布工具。复用已确认的视频、平台文案与封面，不为上传重写文案、重做视频或补做全片评分。

## 授权与当前边界

- “上传，等我手动发布”只授权上传文件、填表、应用封面及保留待发布页面。不要点发布、投稿、提交审核、立即发布或定时发布。
- 用户说已自行上传、暂停或取消，立即停止页面操作、后续平台任务和重试。可以按新指令整理本地脚本；不能继续验证线上状态。
- 不覆盖用户已填的非空标题、描述和已有封面。先核对实际页面；不同于本地文案时保留并报告，不自动修正。`overwrite_existing` 默认 false，开启前必须已有本轮具体修改授权。
- 用户明确要求上传的已授权文件可以暂存；原视频缺少听审等验收的事实仍须如实交接，上传成功不代表通过发布验收。
- 登录由用户完成。验证码/扫码出现时请求必要登录并继续其他独立工作；不提取 cookies、读取账号存储、复制浏览器 profile 或重启用户浏览器来获得登录状态。

## 实际操作顺序

1. 绑定具体视频路径/hash、A或B封面及三比例、已确认标题和描述。选择平台实际要求的比例，不把封面接触表当上传文件。
2. 定位用户当前页面与登录载体。优先已有浏览器工具；本脚本可连接**已有本地 CDP**，或在 macOS 按**明确的 Chrome 主进程 PID**操作。不要只用应用名选择 Chrome：同时打开主 profile 和自动化 profile 时，AppleScript 会命中另一个实例。
3. 微信客户端内“视频号助手”与 Chrome 网页不是同一登录会话。这里的脚本不操作微信内置 WebView；仅原生窗口已登录时应由可用的 GUI 工具继续，或请用户打开/登录网页。不能把公众号 `mp.weixin.qq.com` 当作视频号 `channels.weixin.qq.com`。
4. `inspect` 读取实际上传页，记录当前 CSS 映射。选择器必须唯一；平台会改版，不内置一组猜测选择器冒充四平台已适配。未打开封面面板或封面 input 尚未出现时，先完成 video 步骤，再检查和配置 cover 步骤。
5. 上传后等待**平台可见的上传/处理完成状态**，而非只看到本地 input 选择了文件；按平台实际控件填写标题、描述、标签（标签可作为已批准描述的一部分，特殊标签控件由 GUI 单独处理）。应用封面后检查裁切确认及真实缩略图。不要仅根据文件名、任务返回或百分比瞬间100%就说完成。
6. 实际查看四个平台的最终页面：视频正确、处理完成、封面A正确、标题/描述正确或按授权保留、裁切无损、页面未发布。保存各平台观察证据及状态；缺失登录、裁切或转码仍标记未完成。最后告诉用户哪些页面可手动发布。

## 可复用脚本

入口：`scripts/stage_video_uploads.py`，共享 DOM：`stage_upload_dom.js`，macOS 桥接：`chrome_stage_bridge.js`。

默认仅本地检查，不访问浏览器：

```bash
python3 scripts/stage_video_uploads.py plan /path/to/manifest.json
python3 scripts/stage_video_uploads.py stage /path/to/manifest.json
```

已有本地 CDP 可用时需要 Python Playwright；不自动安装或启动/退出浏览器：

```bash
python3 scripts/stage_video_uploads.py inspect /path/to/manifest.json --platform douyin --cdp http://127.0.0.1:9222
python3 scripts/stage_video_uploads.py stage /path/to/manifest.json --platform douyin --step video --cdp http://127.0.0.1:9222 --execute
# 上传后inspect查到封面控件，再分别执行 metadata、cover，或已具备全部映射时用默认all。
```

macOS 已有 Chrome 且无 CDP 时，可选 `--chrome-pid <当前主进程PID>` 替代 `--cdp`。桥接使用 ScriptingBridge、AppleEvents及文件选择器，不导出登录数据；需要系统已允许相关自动化/辅助功能权限和 Chrome AppleEvents JavaScript。macOS回退目前只接受一个 Chrome 窗口，多窗口使用CDP或先由用户整理目标窗口。`--open-missing` 才会在现有 profile 新开缺少的平台页，`inspect` 永远不新开标签或导航现有草稿。

### 清单结构

清单保存素材、文案和页面控件，不保存密码、cookies、令牌或带认证参数的URL。相对文件路径以清单目录解析。各平台 key：`wechat`、`douyin`、`bilibili`、`xiaohongshu`。四平台可一次配置，也可只配一个。

```json
{
  "video": "/absolute/path/video.mp4",
  "video_sha256": "optional_expected_sha256",
  "reference_only": false,
  "platforms": {
    "wechat": {
      "cover": "/absolute/path/A-cover-4x3.png",
      "title": "已确认短标题",
      "description": "已确认描述",
      "overwrite_existing": false,
      "ready_pattern": "上传完成|处理完成",
      "selectors": {
        "video": "input#observed-video-file",
        "upload_ready": "#observed-completed-status",
        "title": "input#observed-title",
        "description": "#observed-description",
        "cover": "input#observed-cover-file",
        "cover_ready": "#observed-selected-cover",
        "cover_confirm": "[role=dialog] button.observed-confirm"
      }
    }
  }
}
```

上述CSS只是结构示例，不能直接照抄当真实平台选择器。`existing_video`、`existing_cover`可选，用实际页面的可见已填元素保留已有内容；保留不等于核实它就是本次素材，仍需人工/代理实际看图检查。`cover_ready`应指向已应用的真实缩略图或明确状态，不要选永远存在的空白容器。网页非标准/Shadow DOM上传控件由当轮浏览器工具或GUI处理，不能放宽文件 input 类型检查。

## 技术保证与验证边界

- 主脚本默认不创建浏览器连接；只有 `stage --execute` 才进行上传/填表。`reference_only:true`清单在主入口会被拒绝执行，适用于用户已自行完成/取消的这一批。未来新授权任务另建清单。
- 主入口无公开发布、投稿或提交审核命令；DOM helper只允许文件 input、文本字段、完成状态读取，以及**封面/裁剪对话框内**确定/完成按钮。它不限制用户本人或其他程序手动发布，不宣称平台全局被锁定。
- 非唯一选择器、非文件 input、发布按钮冒充封面确定、意外域名、不同已选文件均停止相应操作。无原生文件选择器 sheet 时不把路径粘贴到页面。
- DOM字段回读只证明页面可见值；不会把它说成服务器已持久保存的草稿。脚本不点击通用“保存/发布”按钮，不保证跨设备草稿恢复。
- 状态文件、逐平台checkpoint和可用时的截图保存在 `upload-evidence/`。`actual_visual_review`和`persistence_verified`默认 false；必须实际观察后另记录验收，不能直接改字段代替检查。`publish_action_performed:false`仅指本脚本未执行发布，不证明账号当前线上发布状态。
- Ctrl+C停止后续操作；已被浏览器接受的上传可能继续传输，不声称同时取消了浏览器后台网络任务。

## 本次经验与实测状态（2026-10-17）

已实测：按 PID 读取主 Chrome 标签、执行读取页面标题的 JavaScript、通过System Events新开标签；按应用名命中另一个profile的失败已修正。JXA动态Chrome命令应通过 `performSelectorWithObject('executeJavascript:', ...)` 调用，普通 `.executeJavascript()`桥接未工作。避免直接使用本次不工作的SB tab构造器。

本轮用户在实际文件上传前自行完成并取消了自动操作。故**四平台完整上传、当前页面CSS、macOS文件选择器、React表单持久化、封面裁剪均未完成线上联调**。离线测试覆盖本地默认模式、目标域名/hash、保留非空内容、拒绝发布按钮、缺失映射、增量步骤及取消后参考清单拦截；不将这些测试说成平台上传成功。
