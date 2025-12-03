import os
import sys
from fill_report import ReportFiller
from gen_content import generate_single_config

def batch_generate_configs(template_path, output_dir, count):
    os.makedirs(output_dir, exist_ok=True)
    with open(template_path, 'r', encoding='utf-8') as f:
        template_content = f.read()
    for i in range(1, count + 1):
        filename = f"实验{i}.txt"
        filepath = os.path.join(output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as out:
            out.write(template_content)
    print(f"已生成 {count} 个配置文件于 {output_dir}")

def batch_generate_ai_content(input_dir, output_dir, sys_prompt_path, user_prompt_path):
    """批量使用AI生成配置文件内容"""
    os.makedirs(output_dir, exist_ok=True)
    print(f"开始批量生成AI内容...")
    print(f"输入目录: {input_dir}")
    print(f"输出目录: {output_dir}")
    print("=" * 60)
    
    success_count = 0
    skip_count = 0
    fail_count = 0
    
    for fname in sorted(os.listdir(input_dir)):
        if fname.endswith('.txt'):
            print(f"\n处理文件: {fname}")
            config_path = os.path.join(input_dir, fname)
            output_path = os.path.join(output_dir, fname)
            
            try:
                result = generate_single_config(config_path, sys_prompt_path, user_prompt_path, output_path)
                if result:
                    success_count += 1
                    print(f"✓ 成功生成: {fname}")
                else:
                    skip_count += 1
                    print(f"⊘ 已跳过: {fname}")
            except Exception as e:
                fail_count += 1
                print(f"✗ 生成失败: {fname}")
                print(f"  错误: {e}")
    
    print("\n" + "=" * 60)
    print(f"批量生成完成！")
    print(f"成功: {success_count} | 跳过: {skip_count} | 失败: {fail_count}")
    print(f"总计: {success_count + skip_count + fail_count} 个文件")

def batch_generate_reports(config_dir, template_path, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    for fname in os.listdir(config_dir):
        if fname.endswith('.txt'):
            config_path = os.path.join(config_dir, fname)
            filler = ReportFiller(config_path, template_path)
            filler.fill()
            clean_id = ''.join(c for c in filler.config.get("学号", "") if c not in '\\/:*?"<>|\n')
            clean_name = ''.join(c for c in filler.config.get("姓名", "") if c not in '\\/:*?"<>|\n')
            base_name = os.path.splitext(fname)[0]
            report_name = f"{clean_id}_{clean_name}_{base_name}.docx"
            report_path = os.path.join(output_dir, report_name)
            filler.save(report_path)

def main():
    import argparse
    parser = argparse.ArgumentParser(description="批量生成配置和实验报告")
    parser.add_argument('--gen-configs', action='store_true', help='批量生成配置文件')
    parser.add_argument('--template', type=str, default='配置模板.txt', help='配置模板路径')
    parser.add_argument('--outdir', type=str, default='source', help='配置文件输出文件夹')
    parser.add_argument('--count', type=int, default=5, help='生成配置文件数量')
    
    parser.add_argument('--gen-ai', action='store_true', help='批量使用AI生成配置内容')
    parser.add_argument('--inputdir', type=str, default='source', help='AI生成输入配置文件夹')
    parser.add_argument('--aioutdir', type=str, default='output', help='AI生成输出文件夹')
    parser.add_argument('--sysprompt', type=str, default='prompts/sys_prompt.txt', help='系统提示词路径')
    parser.add_argument('--userprompt', type=str, default='prompts/user_prompt.txt', help='用户提示词路径')
    
    parser.add_argument('--gen-reports', action='store_true', help='批量生成实验报告')
    parser.add_argument('--configdir', type=str, default='source', help='配置文件夹')
    parser.add_argument('--docxtemplate', type=str, default='实验报告模板.docx', help='实验报告模板路径')
    parser.add_argument('--outputdir', type=str, default='output', help='实验报告输出文件夹')
    args = parser.parse_args()

    if args.gen_configs:
        batch_generate_configs(args.template, args.outdir, args.count)
    if args.gen_ai:
        batch_generate_ai_content(args.inputdir, args.aioutdir, args.sysprompt, args.userprompt)
    if args.gen_reports:
        batch_generate_reports(args.configdir, args.docxtemplate, args.outputdir)

if __name__ == '__main__':
    main()
