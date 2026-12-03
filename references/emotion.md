# Seed TTS 3.0 音频标签（Inline Tag）参考

> 来源：火山引擎官方文档《豆包语音合成模型 音频标签（Inline Tag）使用最佳实践》
> 标签直接写在待合成文本里，不会被人声朗读出来。

## 1. 基础规则

1. 只认**英文方括号** `[tag]`，中文括号/其他写法无效。
2. 只能用集合内的标签，不支持的标签会被过滤掉（也不会读出来）；不要自造标签。
3. 单个标签长度不超过 100 字符，超长会当普通文本读出来。
4. **控制类标签**作用于其后的所有文本，直到遇到下一个控制类标签或句子被切分。
5. **副语言标签**只在当前位置插入拟声，不影响前后文的情绪。

## 2. 情绪和基础属性控制类型（54 个）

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

## 3. 副语言类型（28 个）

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
