import os
from docx import Document

class ReportFiller:
    def __init__(self, config_path, template_path):
        self.config_path = config_path
        self.template_path = template_path
        self.config = self._load_config()
        self.doc = self._load_template()

    def _load_config(self):
        config = {}
        current_key = None
        with open(self.config_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if "$$$" in line:
                    line = line.split("$$$", 1)[0].rstrip()
                if not line:
                    continue
                if line.startswith('[') and line.endswith(']'):
                    current_key = line[1:-1]
                elif current_key and line:
                    if current_key in config:
                        config[current_key] += "\n" + line
                    else:
                        config[current_key] = line
        return config

    def _load_template(self):
        if not os.path.exists(self.template_path):
            raise FileNotFoundError(f"模板文件 '{self.template_path}' 不存在")
        return Document(self.template_path)

    def _process_paragraph(self, paragraph, key, value):
        # Try replacing in single run
        for run in paragraph.runs:
            if key in run.text:
                for sep in ["：", ":", ""]:
                    full_key = f"{key}{sep}"
                    if full_key in run.text:
                        run.text = run.text.replace(full_key, f"{full_key}{value}")
                        return
                run.text = run.text.replace(key, f"{key}：{value}")
                return

        # Try replacing across multiple runs
        runs = paragraph.runs
        if len(runs) > 1:
            full_run_text = ''.join(run.text for run in runs)
            for sep in ["：", ":", ""]:
                full_key = f"{key}{sep}"
                idx = full_run_text.find(full_key)
                if idx != -1:
                    char_count = 0
                    start_run = end_run = None
                    for i, run in enumerate(runs):
                        run_len = len(run.text)
                        if start_run is None and char_count + run_len > idx:
                            start_run = i
                        if start_run is not None and char_count + run_len >= idx + len(full_key):
                            end_run = i
                            break
                        char_count += run_len
                    merged_text = ''.join(runs[j].text for j in range(start_run, end_run+1))
                    new_text = merged_text.replace(full_key, f"{full_key}{value}")
                    runs[start_run].text = new_text
                    for j in range(start_run+1, end_run+1):
                        runs[j].text = ''
                    return

        # Try replacing in paragraph.text
        full_text = paragraph.text
        for suffix in ["", "：", ":"]:
            full_key = f"{key}{suffix}"
            if full_key in full_text:
                if suffix:
                    new_text = full_text.replace(full_key, f"{full_key}{value}")
                else:
                    new_text = full_text.replace(full_key, f"{key}：{value}")
                paragraph.text = new_text
                return

    def fill(self):
        replaced_keys = set()
        for table in self.doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        for key, value in self.config.items():
                            if key not in replaced_keys:
                                before = paragraph.text
                                self._process_paragraph(paragraph, key, value)
                                after = paragraph.text
                                if before != after:
                                    replaced_keys.add(key)

    def save(self, filename=None):
        if not filename:
            filename = "实验报告_副本.docx"
            if "学号" in self.config and "姓名" in self.config:
                clean_id = "".join(c for c in self.config["学号"] if c not in '\\/:*?"<>|\n')
                clean_name = "".join(c for c in self.config["姓名"] if c not in '\\/:*?"<>|\n')
                filename = f"{clean_id}_{clean_name}_实验报告.docx"
        self.doc.save(filename)
        print(f"生成成功: {filename}")

def main():
    filler = ReportFiller('config.txt', '实验报告模板.docx')
    filler.fill()
    filler.save()

if __name__ == '__main__':
    main()