# From Video To Final Feishu Course Notes

This reference documents the complete workflow proven during the "廖桔讲私域商业模式" course-video task. Use it for future course videos.

## 0. Output Goal

The target is not a short summary. The target is a **readable near-verbatim course handout**:

- Content retention: normally 95%+ of the transcript.
- Paragraphs: short, readable, with real blank lines.
- Structure: title, directory, level-2 and level-3 headings.
- Learning aids: "这一节先抓这几个点", "具体怎么做", key bolding, and "金句" blocks.
- Screenshots: inserted near matching content.
- Final file: Markdown + Word, optionally imported into Feishu/Lark.

## 1. Locate And Prepare

Create one output folder per lesson:

```text
course-video-output/
  lesson-name/
    transcript.json
    transcript.srt
    notes/
      images/
      course-notes-readable-actionable.md
      course-notes-readable-actionable.docx
```

Check dependencies:

```bash
ffmpeg -version
python --version
```

Recommended Python packages:

```bash
pip install faster-whisper imageio-ffmpeg python-docx opencc-python-reimplemented
```

For PDF reference/style review:

```bash
pip install pdfplumber pypdf pymupdf
```

## 2. Transcribe

Prefer this order:

1. Existing `.srt`, `.vtt`, or Whisper JSON.
2. Local `faster-whisper`.
3. Local `whisper` CLI.
4. User-approved API transcription.

If using the bundled script:

```bash
python scripts/transcribe_video.py --video lesson.mp4 --out lesson-output --model small
```

For large videos or memory errors, chunk audio. A 90-minute course may fail if processed as one giant audio file.

Quality note:

- `tiny` is fast but may create many ASR mistakes.
- `small` or an API transcription usually gives cleaner Chinese.
- If the user wants production-level notes, recommend better transcription before final polishing.

## 3. Extract Screenshots

Use:

```bash
python scripts/build_course_notes.py \
  --video lesson.mp4 \
  --transcript transcript.srt \
  --out notes \
  --screenshot-every 300
```

Screenshot rules:

- Insert screenshots every 3-5 minutes by default.
- Prefer frames showing slides, diagrams, tools, frameworks, or case examples.
- Avoid blank frames, repeated speaker-only frames, and loading screens.
- Never invent screenshots.

## 4. Normalize Text

If the output is Traditional Chinese, convert to Simplified Chinese using OpenCC.

Then apply a course-specific ASR replacement dictionary. Keep replacements conservative.

Typical Chinese course-video replacements:

```text
廖局/尿局/料局 -> 廖桔
思语/失与/私余/事与 -> 私域
微信举证 -> 微信矩阵
客户自训完 -> 客户自循环
竖程班/数成班 -> 速成班
低层本 -> 低成本
有站 -> 有赞
转行率 -> 转化率
贡买平次 -> 购买频次
客代价 -> 客单价
```

Do not over-correct uncertain names or business terms.

## 5. Build The 95% Near-Verbatim Version

This is the first real writing pass. It should preserve the course.

Allowed cleanup:

- Remove meaningless口头禅: `好不好`, `是吧`, `打个1`, `扣1`, `有没有听懂`.
- Remove repeated independent fillers: `那么`, `呢`, `啊`, `好` when they carry no meaning.
- Fix punctuation and paragraph breaks.
- Fix obvious ASR errors.
- Add headings and screenshot captions.

Forbidden cleanup:

- Do not compress examples into summaries.
- Do not delete formulas, numbers, names, cases, platform names, tools, or step-by-step instructions.
- Do not reduce a 20,000-character transcript to a 3,000-character summary unless asked.

Use rough retention checking:

```python
raw_chars = sum(len(seg["text"]) for seg in transcript["segments"])
cleaned_chars = sum(len(cleaned_segment) for cleaned_segment in cleaned_segments)
retention = cleaned_chars / raw_chars
```

Keep retention around 95% or higher unless the user requests a summary.

Important: Do not put this retention statistic into the final document. It is only for internal QA.

## 6. Upgrade To Readable Actionable Version

After the near-verbatim pass, make it easier for a new reader to understand and apply.

For each major section, add:

```markdown
### 这一节先抓这几个点

- **核心理解 1**

- **核心理解 2**
```

Then keep the near-verbatim body.

At the end of each major section, add:

```markdown
### 具体怎么做

- 可执行动作 1。

- 可执行动作 2。
```

This improves readability without deleting the original content.

## 7. Formatting Standards

Follow the user's reference style:

- Include a title and directory.
- Use level-2 headings for major sections.
- Use level-3 headings for subtopics.
- Keep each paragraph short, usually 80-130 Chinese characters.
- Add real blank lines between paragraphs.
- Bold important terms and framework phrases.
- Use `> **金句：...**` only for short reusable statements. Do not wrap a whole messy paragraph as a gold quote.
- Do not add internal notes such as:
  - `内容保留率粗略估算...`
  - `原始转写，精修后保留...`
  - `这是一份按参考范本...`
  - `处理原则是...`

## 8. Word Export

Use `python-docx`.

Critical Feishu lesson:

- Feishu may collapse Word paragraph spacing.
- Therefore, after each paragraph, insert a real empty paragraph.
- Do not rely only on `space_after`.

Before upload, verify the Word text:

```python
import zipfile, re
xml = zipfile.ZipFile(docx_path).read("word/document.xml").decode("utf-8")
text = re.sub("<[^>]+>", "", xml)
assert "???" not in text
assert "内容保留率" not in text
```

## 9. Feishu/Lark Import

Use `lark-cli drive +import` from the file's directory:

```bash
lark-cli drive +import --as user --file ./course-notes-readable-actionable.docx --type docx --name "课程标题 易读实操版"
```

Important:

- `lark-cli drive +import` expects a relative file path.
- If permissions are missing, run `lark-cli auth login` with required scopes.
- If the Feishu document has no blank lines, regenerate the docx with actual blank paragraphs.

## 10. Recommended Final File Names

Use a progression like:

```text
course-notes.md                         # initial scaffold
course-notes-simplified.md              # simplified Chinese if needed
course-notes-near-verbatim.md           # 95%+ cleaned transcript
course-notes-reference-style.md         # reference-format version
course-notes-readable-actionable.md     # final recommended version
course-notes-readable-actionable.docx   # final Word/Feishu version
```

## 11. Common Failure Modes

### Garbled Chinese

Cause: piping Chinese text through PowerShell/Python with the wrong encoding.

Fix:

- Write UTF-8 files using `apply_patch`, `Set-Content -Encoding UTF8`, or Python file writes.
- Avoid embedding long Chinese strings inside PowerShell heredocs when paths or terminal encoding are unstable.
- Always read back the generated Markdown/Docx before uploading.

### Summary Instead Of Near-Verbatim

Cause: over-aggressive summarization.

Fix:

- Start from transcript segments.
- Clean segment by segment.
- Add guide/action sections around the content rather than replacing it.

### No Blank Lines In Feishu

Cause: Feishu collapses paragraph spacing imported from Word.

Fix:

- Insert actual empty paragraphs between content paragraphs in the docx.

### Weak Transcription Quality

Cause: small local ASR model or noisy audio.

Fix:

- Explain the limitation.
- Use a stronger model/API if the final note quality matters.
- Add a replacement dictionary for frequent terms.

## 12. Final QA Checklist

Before final delivery:

- Markdown and Word are readable Chinese, not garbled.
- No internal production notes are in the user-facing document.
- Paragraphs are short and separated by real blank lines.
- Major sections have "这一节先抓这几个点".
- Major sections have "具体怎么做".
- Important concepts are bolded.
- Gold quotes are short and useful.
- Screenshots are embedded and relevant.
- Feishu link opens successfully if imported.
