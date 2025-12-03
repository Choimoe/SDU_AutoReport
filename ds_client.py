import requests
import json
import sys

def chat_with_ai(system_prompt, user_message, model="deepseek", stream=False):
    url = "http://127.0.0.1:8000/v1/chat/completions"
    
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ],
        "stream": stream
    }
    
    print(f"使用模型: {model}")
    print(f"用户消息长度: {len(user_message)}")
    
    try:
        response = requests.post(url, json=payload, timeout=60)
        response.raise_for_status()
        
        result = response.json()
        
        print(f"HTTP状态码: {response.status_code}")
        
        # 检查响应结构
        if 'choices' in result and len(result['choices']) > 0:
            if 'message' in result['choices'][0]:
                ai_response = result['choices'][0]['message'].get('content', '')
                print(f"AI响应长度: {len(ai_response)}")
                
                if ai_response:
                    print(f"AI响应: {ai_response[:100]}...")  # 只显示前100个字符
                else:
                    print("警告: AI响应内容为空!")
                    print(f"完整响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
            else:
                print(f"错误: 响应中没有message字段")
                print(f"完整响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
                ai_response = None
        else:
            print(f"错误: 响应中没有choices字段或choices为空")
            print(f"完整响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
            ai_response = None
        
        return ai_response
            
    except requests.exceptions.RequestException as e:
        print(f"请求失败: {e}")
        return None
    except KeyError as e:
        print(f"响应格式错误: {e}")
        print(f"原始响应: {response.text}")
        return None
    except Exception as e:
        print(f"未知错误: {e}")
        return None


if __name__ == "__main__":
    if len(sys.argv) >= 3:
        system_prompt = sys.argv[1]
        user_message = sys.argv[2]
    else:
        print("请输入系统提示词（按Ctrl+D结束输入）:")
        system_prompt = ""
        try:
            while True:
                line = input()
                system_prompt += line + "\n"
        except EOFError:
            pass
        
        print("\n请输入用户消息:")
        user_message = input().strip()
    
    chat_with_ai(system_prompt, user_message)