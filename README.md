# SDU AutoReport

山东大学计算机科学与技术学院实验报告自动生成工具。支持基于 txt 配置文件生成 docx 报告，也可通过 AI 辅助自动填写实验步骤、结论等内容。

## 功能特性

- **配置驱动**：通过文本配置文件定义报告各字段内容，自动填充至 Word 模板
- **AI 辅助生成**：使用深度学习模型自动生成实验步骤、结论分析等段落
- **批量处理**：支持批量生成配置模板、AI 内容生成、Word 报告输出
- **灵活定制**：可自定义系统提示词和用户提示词，控制生成内容的风格和要求

## 快速开始

### 环境准备

安装依赖包：

```bash
pip install python-docx
```

### 启动 AI 服务

下载 `SDU_DeepSeek`，启动 API 服务：

```bash
cd SDU_DeepSeek
python main.py
```

服务将在 `http://127.0.0.1:8000` 上运行。首次启动需要输入山大统一认证账号密码。

### 配置文件格式

配置文件采用键值对格式，键名用方括号包裹，后接具体内容：

```
[学号]
202XYYAA0214

[姓名]
丰川祥子

[实验题目]
碧い瞳の中に

[实验步骤与内容]
<GEN>

[结论分析与体会]
<GEN>

[prompt]
$$$三个美元符号后面表示注释
可以写出多行内容
在绝望的尽头，你许愿 “想要忘记一切”。
醒来时，你失去了记忆，被困在一座陌生的洋馆里。

那里出现了几位神秘少女。
在她们的引导下，你踏上了寻找失去记忆的旅程 ——

最终，等待你的究竟是 “救赎”，
还是 “更深的绝望”——
```

`<GEN>` 标记表示该字段需要 AI 生成内容。`[prompt]` 字段提供实验相关信息，供 AI 参考。

## 使用方法

### AI 辅助生成内容

为单个配置文件生成 AI 内容：

```bash
python gen_content.py
```

默认处理 `source/实验1.txt`，生成结果保存至 `output` 目录。

### 批量操作

批量生成配置模板：

```bash
python main.py --gen-configs --count 10 --outdir source
```

批量 AI 生成内容：

```bash
python main.py --gen-ai --inputdir source --aioutdir generated
```

批量生成 Word 报告：

```bash
python main.py --gen-reports --configdir generated --outputdir reports
```

## 提示词定制

系统提示词和用户提示词分别位于 `prompts/sys_prompt.txt` 和 `prompts/user_prompt.txt`。

在提示词中可使用占位符：
- `[PROMPT]`：替换为配置文件中的 `[prompt]` 字段内容
- `[KEYS]`：替换为需要生成的字段名称

修改提示词可调整生成内容的语气、格式和详细程度。

## 命令行参数

### 配置模板生成

```
--gen-configs        启用配置模板生成
--template PATH      配置模板路径（默认：配置模板.txt）
--outdir PATH        输出目录（默认：source）
--count N            生成数量（默认：5）
```

### AI 内容生成

```
--gen-ai             启用 AI 生成
--inputdir PATH      输入配置目录（默认：source）
--aioutdir PATH      输出目录（默认：output）
--sysprompt PATH     系统提示词路径（默认：prompts/sys_prompt.txt）
--userprompt PATH    用户提示词路径（默认：prompts/user_prompt.txt）
```

### Word 报告生成

```
--gen-reports        启用报告生成
--configdir PATH     配置文件目录（默认：source）
--docxtemplate PATH  Word 模板路径（默认：实验报告模板.docx）
--outputdir PATH     输出目录（默认：output）
```

## 工作流程

典型的完整流程：

1. 准备 Word 报告模板和配置模板文件
2. 批量生成配置文件：`python main.py --gen-configs --count 10`
3. 编辑配置文件，填写学号、姓名等基本信息，在需要生成的字段处标记 `<GEN>`
4. 启动 AI 服务：`cd SDU_DeepSeek && python main.py`
5. 批量生成内容：`python main.py --gen-ai --inputdir source --aioutdir generated`
6. 批量生成报告：`python main.py --gen-reports --configdir generated --outputdir final`

## 注意事项

AI 服务依赖山东大学校内 AI 平台，需要有效的统一认证账号。生成的内容会自动清理末尾的审查绕过文本。

配置文件中 `[prompt]` 为空或无 `<GEN>` 标记时，该文件会被自动跳过。

批量生成时保持原文件名不变，便于后续处理和对应关系管理。

## 许可证

本项目基于 MIT 许可证开源。
