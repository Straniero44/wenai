# Seed TTS 3.0 音频标签（Inline Tag）参考

> 来源：火山引擎官方文档《豆包语音合成模型 音频标签（Inline Tag）使用最佳实践》
> 仅 Seed TTS 3.0 系列支持；标签直接写在待合成文本里，不会被人声朗读出来。

## 一、基础规则

1. 只认**英文方括号** `[tag]`，中文括号/其他写法无效。
2. 只能用集合内的标签，不支持的标签会被过滤掉（也不会读出来）；不要自造标签。
3. 单个标签长度不超过 100 字符，超长会当普通文本读出来。
4. **控制类标签**作用于其后的所有文本，直到遇到下一个控制类标签或句子被切分。
5. **副语言标签**只在当前位置插入拟声，不影响前后文的情绪。
6. SSML 输入模式与音频标签模式互斥。
7. 不同接口支持范围不同：单向流式 82 个全支持；双向流式仅 37 个闭集合。
8. 开启标签解析时需打开 Markdown 过滤；不支持与 Markdown 语法/链接/括号嵌套。

## 二、情绪与基础属性（54 个）

| 英文 | 中文 | 英文 | 中文 |
|---|---|---|---|
| [happy] | [开心] | [commanding] | [命令] |
| [excited] | [兴奋] | [pleading] | [恳求] |
| [bored] | [无聊] | [reassuring] | [安抚] |
| [sad] | [伤心] | [sarcastic] | [讽刺] |
| [distressed] | [心理痛苦] | [laughing] | [边笑边说] |
| [angry] | [生气] | [crying] | [边哭边说] |
| [nervous] | [紧张] | [disappointed] | [失望] |
| [fearful] | [恐惧] | [hopeless] | [无望] |
| [panicked] | [恐慌] | [desperate] | [急切无助] |
| [surprised] | [惊讶] | [frustrated] | [挫败] |
| [disgusted] | [厌恶] | [worried] | [担心] |
| [curious] | [好奇] | [embarrassed] | [尴尬] |
| [puzzled] | [疑惑] | [guilty] | [愧疚] |
| [confident] | [自信] | [thoughtful] | [若有所思] |
| [indifferent] | [冷漠] | [whispering] | [耳语] |
| [very low pitch] | [音高很低] | [soft] | [轻柔发声] |
| [low pitch] | [音高低] | [shouting] | [大喊] |
| [high pitch] | [音高高] | [muttering] | [咕哝] |
| [very high pitch] | [音高很高] | [weak] | [无力] |
| [very slow] | [语速很慢] | [tired] | [疲惫] |
| [slow] | [慢速] | [in pain] | [疼痛中说话] |
| [fast] | [快速] | [panting] | [边喘气边说] |
| [very fast] | [语速很快] | [trembling] | [声音颤抖] |
| [very quiet] | [极低音量] | [stammering] | [结巴] |
| [quiet] | [低音量] | [sympathetic] | [同情] |
| [loud] | [高音量] | [serious] | [严肃] |
| [very loud] | [极高音量] | [hurried] | [急促] |

## 三、副语言（28 个）

| 英文 | 中文 | 英文 | 中文 |
|---|---|---|---|
| [laughs] | [笑声] | [sighs] | [叹气] |
| [chuckles] | [轻笑] | [pants] | [喘息] |
| [giggles] | [咯咯笑] | [wheezing] | [喘鸣] |
| [whimpers] | [呜咽] | [clears throat] | [清嗓] |
| [cries] | [哭声] | [coughs] | [咳嗽] |
| [sobs] | [抽泣] | [grunts] | [闷哼] |
| [wails] | [嚎哭] | [groans] | [呻吟] |
| [screams] | [尖叫] | [sniffs] | [抽鼻子] |
| [scoffs] | [轻蔑哼声] | [sneezes] | [打喷嚏] |
| [inhales] | [吸气] | [smacks lips] | [咂嘴] |
| [inhales deeply] | [深吸气] | [clicks tongue] | [啧舌] |
| [gasps] | [倒吸气] | [yawns] | [打哈欠] |
| [exhales] | [呼气] | [laughing hysterically] | [失控狂笑] |
| [exhales sharply] | [急促呼气] | [swallows] | [吞咽] |

## 四、NSFW 场景常用组合

- 呻吟：[groans] [moans→用 groans 代替]
- 喘息：[pants] / [panting]
- 耳语：[whispering]
- 颤抖：[trembling]
- 抽泣/哭腔：[cries] [sobs] [whimpers]
- 倒吸气：[gasps]
- 吞咽：[swallows]
- 疼痛：[in pain]
- 疲惫：[tired] [weak]
- 害羞/尴尬：[embarrassed]
- 恳求：[pleading] [desperate]
- 安抚/温柔：[reassuring] [soft] [sympathetic]

## 五、最佳实践

1. 情绪转折处明确切换标签：
   `[sad] 原以为这次没机会了。[happy] 刚收到通知，我们入选了！`
2. 副语言标签不要再写拟声词：用 `[laughs] 这个主意太好了！`，不要 `[laughs] 哈哈哈……`
3. 情绪与拟声可组合：`[happy] 太好了！[laughs] 今晚就试试。`
4. 只用集合内写法，不自造标签。

## 六、示例（中文）

`[happy] 这家路边摊的麻辣烫绝了呀。[coughs] 红油呛到气管了，辣死我了。[hurried] 快把冰水递给我！[sighs] 总算活过来了。`
