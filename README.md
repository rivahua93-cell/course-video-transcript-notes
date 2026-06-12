# Course Video Transcript Notes Skill

这是一个给 Codex / Workbuddy 使用的课程视频整理 skill。

它可以把本地课程视频整理成：

- 简体中文精修逐字稿
- 一级、二级、三级标题
- 短段落和真实空行
- 关键词加粗或标红
- 对应课程截图
- Word / Markdown 输出
- 可导入飞书文档

## 适合谁用

适合需要整理网课、训练营、私域课、社群课、直播回放的人。

不需要懂代码。按下面步骤操作即可。

## 安装前准备

你需要有：

1. Windows 电脑。
2. Codex 或 Workbuddy，二选一。
3. Python 3.10 或以上版本。

如果没有 Python，请先下载：

```text
https://www.python.org/downloads/windows/
```

安装 Python 时一定要勾选：

```text
Add python.exe to PATH
```

## 下载这个 skill

打开本仓库页面，点击：

```text
Code -> Download ZIP
```

下载后解压。

## 安装到 Codex

1. 打开解压后的文件夹。
2. 右键 `install-codex.ps1`。
3. 选择“使用 PowerShell 运行”。
4. 安装完成后，运行 `install-dependencies.ps1`。
5. 重启 Codex。

如果脚本不能运行，手动复制：

```text
course-video-transcript-notes
```

到：

```text
C:\Users\你的电脑用户名\.codex\skills
```

## 安装到 Workbuddy

1. 打开解压后的文件夹。
2. 右键 `install-workbuddy.ps1`。
3. 选择“使用 PowerShell 运行”。
4. 安装完成后，运行 `install-dependencies.ps1`。
5. 重启 Workbuddy。

如果脚本不能运行，手动复制：

```text
course-video-transcript-notes
```

到：

```text
C:\Users\你的电脑用户名\.agents\skills
```

## 检查是否安装成功

打开 Codex 或 Workbuddy，输入：

```text
你能看到 course-video-transcript-notes 这个 skill 吗？
```

如果它回答能看到，说明安装成功。

## 开始整理课程视频

把课程视频放到一个单独文件夹，例如：

```text
D:\课程视频\私域课程第一期
```

然后在 Codex 或 Workbuddy 里输入：

```text
请使用 course-video-transcript-notes 这个 skill，整理这个课程视频文件夹：
D:\课程视频\私域课程第一期

请严格按照以下标准执行：
1. 全部使用简体中文。
2. 输出精修逐字稿，不要总结稿。
3. 保留 95% 以上核心内容，保留老师原有逻辑、案例、步骤、数字和关键表达。
4. 删除明显口头禅、重复互动、课堂噪音和转写错误。
5. 每节课必须有一级、二级、三级标题。
6. 标题必须根据内容提炼，禁止用视频文件名当标题。
7. 禁止出现“围绕某句口语展开说明”“课程推进”“具体展开1”“核心内容和操作细节”等低质量标题。
8. 段落要短，段与段之间必须有真实空行。
9. 正文里只对关键词、关键短语、关键数字加粗或标红，不要每段单独写“重点：”。
10. 有视频源时必须插入截图，优先截课程文字、PPT、表格、框架、案例页。
11. 每个视频生成一份 Word 和 Markdown。
12. 如果可以，请导入飞书文档。
13. 最后生成一份本课程总 Markdown 文档。
14. 完成后请自检：文档数量、截图嵌入、标题质量、繁体残留、飞书空行。
```

## 常见问题

### 1. 提示找不到 Python

安装 Python，并确认安装时勾选了：

```text
Add python.exe to PATH
```

### 2. 提示缺少依赖

运行：

```text
install-dependencies.ps1
```

或让 Codex / Workbuddy 执行：

```text
请帮我安装 requirements.txt 里的依赖。
```

### 3. 标题不好

输入：

```text
不要重新转写视频。请基于已有逐字稿重新优化标题结构：
1. 一级标题总结大主题。
2. 二级标题总结具体方法。
3. 三级标题总结底层逻辑、操作方法、案例拆解、注意事项或落地任务。
4. 禁止文件名标题和口语句标题。
```

### 4. 飞书没有空行

输入：

```text
飞书文档里段落之间没有空行，请重新生成 Word，段落之间插入真实空段落后再导入飞书。
```

## 输出标准

这个 skill 默认遵守：

- 简体中文
- 精修逐字稿
- 保留 95% 以上核心内容
- 三级标题
- 真实空行
- 关键词加粗或标红
- 课程截图
- 禁止文件名标题
- 禁止总结化
- 禁止每段都写“重点：”

