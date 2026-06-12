---
name: course-video-transcript-notes
description: Create readable, near-verbatim course notes from local MP4/MOV/MKV course videos. Use when Codex needs to transcribe lecture videos, clean filler words while preserving 95%+ of core content, add structured headings, insert screenshots from the matching video moments, create Word/Markdown outputs, and optionally import the final document to Feishu/Lark.
---

# Course Video Transcript Notes

Turn local course videos into readable course handouts: timestamped transcript, screenshots, cleaned near-verbatim notes, short paragraphs, layered headings, and keyword-level bold highlights.

## Locked User Standard

This workflow has a fixed output standard for Riva's course-video notes. Follow it before every new course batch.

- Output must be **简体中文**. Convert Traditional Chinese and mixed Chinese variants to Simplified Chinese before exporting Word, Markdown, and Feishu documents.
- The final document is a **精修逐字稿**, not a summary. Preserve the teacher's original logic, examples, numbers, steps, cases, and key expressions. Remove only filler words, obvious repetitions, classroom noise, and ASR errors.
- Every lesson must use meaningful hierarchical headings:
  - Document title: lesson name only.
  - 一级标题: summarize the major topic of that section.
  - 二级标题: summarize the concrete topic or method in that section.
  - 三级标题: summarize the underlying logic, operation method, case breakdown, attention point, landing task, or judgment standard.
- Never use the video filename as a fallback section heading. If a topic cannot be confidently inferred, use a structured course-context fallback such as:
  - `开营说明：课程目标、学习方式和考证安排`
  - `学习机制：打卡、作业和激励规则`
  - `操盘手定位：从执行任务到负责项目结果`
  - `裂变基础：活动目标、用户路径和传播逻辑`
  - `裂变素材：海报、文案和朋友圈铺垫`
  - `社群承接：欢迎、互动、答疑和信任建立`
  - `转化设计：从参与兴趣推进到报名成交`
  - `执行管理：节奏、分工、提醒和风险控制`
  - `数据复盘：用结果优化下一轮活动动作`
  - `项目应用：把课程方法落到自己的业务里`
- Never create headings like `围绕“某句口语原文”展开说明`, `课程推进：某句口语`, `具体展开1`, `核心内容和操作细节`, `课程正文`, `精修逐字稿`, or repeated timestamp-only headings.
- If extracted text is too noisy to make a good heading, use a structured fallback:
  - 二级标题: `先明确这一阶段要解决的核心问题`, `拆解具体执行动作和判断标准`, `把方法落到作业、项目和后续应用`.
  - 三级标题: `底层逻辑：这一组内容为什么重要`, `操作方法：执行时要抓住哪些动作`, `落地要求：课后要完成什么结果`, `案例拆解：从实际项目里提炼做法`, `注意事项：执行中容易踩坑的地方`.
- Do not add standalone `重点：...` blocks after each paragraph. Highlight only short keywords, key phrases, important numbers, and strong source sentences inline. Headings and important keywords may be red and bold in Word/Feishu.
- Paragraphs must be short, with real blank lines between paragraphs. For Feishu import, insert actual empty Word paragraphs; paragraph spacing alone is not enough.
- Screenshots are required when source video is available. Insert screenshots near the matching section. Prefer frames with slides, text, tables, frameworks, examples, or course material. Avoid pure speaker/person frames unless the video has no course-text frames.
- For local knowledge-base output, keep one final master Markdown per course. Do not require the user to keep separate local Word/Markdown transcripts unless explicitly requested.
- Before final delivery, run checks:
  - Count all videos and generated documents.
  - Verify each Word document contains embedded images.
  - Check generated Markdown headings for filename-like headings, `围绕“`, `课程推进：`, `具体展开`, and `核心内容和操作细节`.
  - Check the final master Markdown for obvious Traditional Chinese residue.

The default final deliverable should be a **易读实操版精修逐字稿**:

- Preserve at least **95% of the original course content** unless the user explicitly asks for a summary.
- Remove only filler words, repeated classroom interactions, obvious ASR noise, and duplicate starts.
- Keep the teacher's original logic, examples, numbers, formulas, case details, and step-by-step instructions.
- Follow the user's reference format from `第8课 发售期间朋友圈布局&极简营销文案写法.docx`: long-form cleaned transcript with hierarchical headings, not summary notes.
- Add stable `一级标题 / 二级标题 / 三级标题`:
  - `#` or document title: lesson name.
  - `##` / first-level section: major course chapter or large topic, e.g. `一、群发售朋友圈文案布局的底层逻辑`.
  - `###` / second-level section: topic stage or method, e.g. `1. 文案布局前的准备工作`.
  - `####` / third-level section only when needed for sub-methods, e.g. `1.1 用户切入点表格的制作`.
  - In Feishu per-lesson docs, every lesson must contain meaningful section headings below the document title; do not leave a lesson as only paragraphs plus timestamps.
- Keep paragraphs short: preferably 80-130 Chinese characters; never create dense blocks.
- Insert real blank lines between paragraphs. Do not rely only on Word paragraph spacing because Feishu may collapse it.
- Highlight important keywords and short phrases inside the original paragraph with bold text.
- Do not insert a separate `重点：...` block for every paragraph. This interrupts reading and duplicates the transcript.
- Only use standalone quote/callout blocks when the source contains a truly reusable sentence, and keep them rare.
- Do not add "这一节先抓这几个点" or "具体怎么做" unless the user explicitly asks for summary/action sections.
- Insert screenshots near the matching content. Every image must come from the source video.

## Default Workflow

1. **Locate input video**
   - Confirm the video path exists.
   - Create an output folder per video, for example `course-video-output/<lesson-name>/`.

2. **Prepare dependencies**
   - Required for screenshots/audio: `ffmpeg` or `imageio-ffmpeg`.
   - Required for local transcription: `faster-whisper` or another approved transcription tool.
   - Required for Word output: `python-docx`.
   - Required for simplified/traditional conversion if needed: `opencc-python-reimplemented`.

3. **Transcribe with timestamps**
   - Prefer existing `.srt`, `.vtt`, or Whisper JSON if available.
   - If no transcript exists, run `scripts/transcribe_video.py`.
   - Preserve segment timestamps. Do not flatten transcript into untimestamped plain text.
   - For long videos or memory failures, use chunked audio transcription.

4. **Extract screenshots**
   - Use `scripts/build_course_notes.py` to extract screenshots and create initial Markdown.
   - Default screenshot interval: every 3-5 minutes.
   - Prefer meaningful slide/framework/demo moments.
   - Avoid blank frames, duplicated speaker-only frames, or loading screens.

5. **Normalize transcript text**
   - Convert Traditional Chinese to Simplified Chinese if needed.
   - Fix recurring ASR errors using a replacement dictionary.
   - Examples from this course workflow:
     - `廖局/尿局/料局 -> 廖桔`
     - `思语/失与/私余/事与 -> 私域`
     - `微信举证 -> 微信矩阵`
     - `客户自训完 -> 客户自循环`
     - `有站 -> 有赞`
     - `转行率 -> 转化率`
   - Do not silently change uncertain business terms. If unsure, leave the original or mark for review.

6. **Create near-verbatim cleaned notes**
   - First generate a **95%+ content retention version**.
   - Split into section headings based on topic changes, not arbitrary timestamps only.
   - Headings must summarize what that part is about, not repeat generic labels like "核心内容", "课程正文", "精修逐字稿", or "这一段主要讲什么".
   - Remove口头禅 and class interactions such as:
     - `好不好`, `是吧`, `打个1`, `扣1`, `有没有听懂`, repeated `那么/呢/啊` when meaningless.
   - Keep complete reasoning chains and examples.
   - Never shrink a 20,000-character transcript into a 3,000-character summary unless the user asks for "摘要".

7. **Upgrade to readable/actionable final**
   - Add front matter only if useful: title, speaker, note author, and table of contents.
   - Do **not** include internal production notes such as:
     - "内容保留率粗略估算..."
     - "原始转写，精修后保留..."
     - "这是一份按参考范本..."
     - "处理原则是..."
   - Mark key concepts and short phrases with bold text inside the body paragraph.
   - Do not add `> **重点：...**` blocks.
   - Use `> **金句：...**` blocks only for rare, strong, reusable source sentences.
   - Do not add summary/action sections such as "这一节先抓这几个点" or "具体怎么做" unless requested.
   - Do not convert the transcript into bullet-point summary. Bullets are allowed only for actual lists, frameworks, steps, scoring rules, or options mentioned in the course.
   - Keep paragraph blocks short and add a real blank paragraph after each paragraph when exporting to Word/Feishu.

8. **Export**
   - Save Markdown as canonical text output.
   - Save Word `.docx` for Feishu import or user review.
   - Before uploading, inspect the generated `.docx` by reading `word/document.xml` and checking:
     - Chinese is not garbled.
     - Internal production notes are absent.
     - Screenshots are embedded.

9. **Import to Feishu/Lark if requested**
   - Use `lark-cli drive +import --as user --file ./file.docx --type docx --name "<name>"`.
   - Run from the document's directory because `lark-cli drive +import` expects a relative path.
   - If Feishu shows no blank lines, regenerate the Word file with **actual empty paragraphs** between content paragraphs; paragraph spacing alone is not enough.

## Output Standards

The final Markdown should look like:

```markdown
# 01｜课程标题

开场正文段落。保留讲师原有表达和逻辑，只删除明显口头禅、重复互动和课堂噪音。正文中只加粗**关键词**、**关键短语**和**关键数字**。

继续正文段落。段落之间保留真实空行，不要堆成大段。

## 一、一级标题：这一大部分到底讲什么

正文段落。这里是连续讲课内容，不是总结提纲。

### 1. 二级标题：这一组内容的主题

正文段落。根据内容自然分段，保留案例、数字、操作细节和老师的推导过程。

![00:05](images/shot-00-00-05.jpg)

> 截图时间：00:05

#### 1.1 三级标题：具体方法、步骤或案例

整理后的近逐字稿段落。每段尽量短，段与段之间保留真实空行，只在正文里加粗**关键词**和**关键短语**。

如果课程原文里确实有列表、框架、步骤，可以保留为列表：

- **第一点**：原文中的具体说明。

- **第二点**：原文中的具体说明。
```

## Important Rules

- Default to **near-verbatim plus readable structure**, not summary.
- Preserve important examples, names, numbers, tools, formulas, URLs, and claims.
- Do not invent screenshots.
- Do not add production notes into the final user-facing document.
- Do not create repeated standalone `重点：...` paragraphs; use inline bold keywords instead.
- Do not use generic headings such as `课程正文`, `精修逐字稿`, `核心内容整理`, or repeated timestamp-only headings in the final user-facing document.
- Every per-lesson Feishu document should have meaningful hierarchical headings, not just timestamps.
- When exporting to Feishu, insert actual blank paragraphs between paragraphs.
- If the transcript quality is poor because a tiny/local model was used, explain the limitation and recommend rerunning with a stronger model or API transcription for a cleaner final稿.

Read `references/workflow.md` for the full from-zero-to-final workflow and export details.
