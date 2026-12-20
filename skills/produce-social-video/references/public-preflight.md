# 公开项目制作前检查

仅用于新 public_story 项目或公开切片的正式制作。先执行[传播与观看体验 P0](../../social-video-packaging/references/breakout.md)。纸面研究和明确的内部试验可在立项前做。测试记录不能给公开成片放行。

### 原稿与立意

公开项目在 preproduction 记录 copy_mode。按真实委托选用，缺字段的旧公开项目在下一次正式制作前按原对话补齐并复核变化，不能把缺省当有改写权。无需重新审批已授范围。

- create 表示用户没有提供待配音全文，由作者创作或采用现场原声。有旁白时 artifacts.script 指向独立纯台词文件，分镜及原声提示另存。交稿配片禁止选此项。
- locked 表示有完整稿且未授权改写。preproduction.artifacts.original 指向独立保存的原稿 UTF-8 文本，preproduction.original_sha256 填首次收到时的文件 SHA-256。artifacts.script 是待配音的纯文本文件。仅容许不合并英文词或数字的排版空白差异，发音注释和表演停连另存。模板和分镜不可代替两份文本。
- rewrite 仅在用户明确授权改稿时使用。同样绑定 original 和 original_sha256，在 preproduction.rewrite_authorization 留存授权原话及范围。盲读之后独立对照全文，查是否缩题、换立场、丢情绪或越出局部授权。程序无法辨认谁授权、范围是否属实或原稿是否如实登记。

配音前从实际配音队列按顺序逐条导出纯台词文本，不含时间码、朗读标记或序号。运行 `python3 scripts/public_preflight.py brief /路径/brief.json --tts-text /路径/实际配音台词.txt`。通过后用同一队列，变化时重验。核对实际发音仍需听审。只剪原声没有 TTS 时跳过这项队列核对。自定义工具未调用校验器时不会自动阻拦。

### 独立审稿与制作

1. 授权另行核实。brief.json 写实际授权原文，委托制作要在 assumptions 标明授权范围，禁止伪造逐版确认。preproduction.artifacts 中 plan、script、shot_list、storyboard 指向已有文件，相对路径从 brief.json 所在目录算。可复用同一稳定文件，持续追加的日志另存。原声用逐字双语稿。init_project 的 --subject 与 editorial.topic 一致。
2. 先写完实际文件，在 produce-social-video 目录运行 `python3 scripts/public_preflight.py brief /路径/brief.json --bindings`。这只计算哈希。将输出交给独立审阅者，审阅者先盲读再核证，按下方字段在 brief 同目录写 brief.review.json。文件名替换最后一个扩展名。请勿让作者补写独立审查。可复用同一份创作审查；把散文记录放到对应字段，无需重复填表。
3. `python3 scripts/validate_brief.py /路径/brief.json` 和 init_project.py 都会在 public_story 检查相同条件。合格后再进入正式制作。资料变更必须复查受影响结论，不能只更新哈希。临开工前重跑。自定义渲染脚本须在调用前执行相同验证，不声称所有自定义脚本已有自动拦截。
4. 公开切片先 compile，再把上面的 brief 换为 timeline，绑定实际 timeline.json。render 必须加 --scope public，读取 timeline.review.json。账号库内渲染必须标明范围，会员用 member，明确内部试验用 internal。内部版不允许 release-check 放行。不得改范围规避检查。普通库外工具按原方式可用。
5. 下例为空白字段说明，默认 hold。只有独立审阅者在所有实质异议解决后才写 advance 以及空数组 unresolved。否则 hold 或 reject，保留异议。代码只检查记录完整、身份字段不同、结论及文件一致；无法认证身份或自动判断内容，不能把通过说成发布批准。未审或不符，停止该入口。成片另做独立试听和观看。
```json
{
  "bindings": {},
  "decision": "hold",
  "independent": false,
  "author": "",
  "reviewer": "",
  "comparison": "",
  "new_evidence": "",
  "source_locator": "",
  "why_now": "",
  "opening": "",
  "first_exit": "",
  "payoff": "",
  "forward_to": "",
  "countercase": "",
  "unresolved": ["待独立审查"]
}
```
comparison 对照同类强弱样本，有用户原稿时记录与底稿及权限的核对结论。new_evidence 和 source_locator 给听得见或看得见的材料。why_now 写陌生人此刻为什么关心，opening 写首屏到首次回报。first_exit 引用最弱段、观众在等什么和修后承接，保留弱段须说明必要性。payoff 指出实际爽感与兑现，forward_to 给一幕、接收者和转述理由，countercase 说明最强反例。仅有技术提升、作者自评或填表不算解决结构问题，未解决的阻断项留在 unresolved，不得 advance。锁稿的制作前独审只决定原稿保真、事实和配片方案能否推进。把对锁定文字的创作建议单列，不借此擅改或阻拦用户已授权的配片。原稿不符、实质失实或配片本身失效仍须 hold。制作前的 advance 只准开展本阶段，成片能否推荐须另审传播 P0 及完整视听。
