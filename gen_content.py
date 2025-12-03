import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), 'SDU_DeepSeek'))

from ds_client import chat_with_ai


class ExperimentReportGenerator:
    def __init__(self, config_path, sys_prompt_path, user_prompt_path):
        self.config_path = config_path
        self.sys_prompt_path = sys_prompt_path
        self.user_prompt_path = user_prompt_path
        self.config = {}
        self.gen_fields = []
        self.sys_prompt_template = ""
        self.user_prompt_template = ""
        
    def load_config(self):
        current_key = None
        with open(self.config_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.rstrip('\n')
                if line.startswith('[') and line.endswith(']'):
                    current_key = line[1:-1]
                    self.config[current_key] = ""
                elif current_key is not None:
                    if line.strip() == "<GEN>":
                        self.gen_fields.append(current_key)
                        self.config[current_key] = "<GEN>"
                    else:
                        if self.config[current_key]:
                            self.config[current_key] += "\n" + line
                        else:
                            self.config[current_key] = line
        
        print(f"已加载配置文件: {self.config_path}")
        print(f"需要生成的字段: {self.gen_fields}")
        
    def should_skip(self):
        prompt = self.config.get('prompt', '').strip()
        if not prompt:
            print("警告: [prompt] 字段为空，跳过此配置")
            return True
        
        if not self.gen_fields:
            print("警告: 没有 <GEN> 字段，跳过此配置")
            return True
            
        return False
        
    def load_prompt_templates(self):
        with open(self.sys_prompt_path, 'r', encoding='utf-8') as f:
            self.sys_prompt_template = f.read()
        with open(self.user_prompt_path, 'r', encoding='utf-8') as f:
            self.user_prompt_template = f.read()
        print(f"已加载系统提示词: {self.sys_prompt_path}")
        print(f"已加载用户提示词: {self.user_prompt_path}")
        
    def generate_prompts(self, field_name=None):
        sys_prompt = self.sys_prompt_template
        user_info = self.config.get('prompt', '')
        sys_prompt = sys_prompt.replace('[PROMPT]', user_info)
        
        user_prompt = self.user_prompt_template
        if field_name:
            keys_str = field_name
        else:
            keys_str = '、'.join(self.gen_fields)
        user_prompt = user_prompt.replace('[KEYS]', keys_str)
        
        return sys_prompt, user_prompt
        
    def generate_content(self, field_name):
        sys_prompt, user_prompt = self.generate_prompts(field_name)
        
        print(f"\n正在生成字段: {field_name}")
        print("=" * 50)
        
        content = chat_with_ai(sys_prompt, user_prompt, model="deepseek_reasoner_web", stream=False)
        
        if content:
            # 删除跳过审查的无关问题输出
            lines = content.strip().split('\n')
            if len(lines) > 1:
                content = '\n'.join(lines[:-1])
            else:
                content = content.strip()
            
            print(content)
            print("=" * 50)
            return content.strip()
        else:
            print("生成失败")
            print("=" * 50)
            return ""
        
    def generate_all_fields(self):
        for field_name in self.gen_fields:
            content = self.generate_content(field_name)
            self.config[field_name] = content
            print(f"\n字段 [{field_name}] 生成完成\n")
            
    def save_config(self, output_path=None):
        if output_path is None:
            output_dir = os.path.join(os.path.dirname(__file__), 'output')
            os.makedirs(output_dir, exist_ok=True)
            
            base_name = os.path.basename(self.config_path)
            output_path = os.path.join(output_dir, f"generated_{base_name}")
            
        with open(output_path, 'w', encoding='utf-8') as f:
            for key, value in self.config.items():
                f.write(f"[{key}]\n")
                f.write(f"{value}\n\n")
                
        print(f"配置文件已保存到: {output_path}")
        return output_path


def generate_single_config(config_path, sys_prompt_path, user_prompt_path, output_path=None):
    generator = ExperimentReportGenerator(config_path, sys_prompt_path, user_prompt_path)
    
    generator.load_config()
    
    if generator.should_skip():
        return None
    
    generator.load_prompt_templates()
    generator.generate_all_fields()
    
    output_path = generator.save_config(output_path)
    return output_path


def main():
    config_path = os.path.join(os.path.dirname(__file__), 'source', '实验1.txt')
    sys_prompt_path = os.path.join(os.path.dirname(__file__), 'prompts', 'sys_prompt.txt')
    user_prompt_path = os.path.join(os.path.dirname(__file__), 'prompts', 'user_prompt.txt')
    
    output_path = generate_single_config(config_path, sys_prompt_path, user_prompt_path)
    
    if output_path:
        print(f"\n实验报告内容生成完成！")
        print(f"生成的配置文件: {output_path}")
        print(f"可以使用 fill_report.py 将此配置填入报告模板")
    else:
        print(f"\n配置文件已跳过")


if __name__ == '__main__':
    main()
