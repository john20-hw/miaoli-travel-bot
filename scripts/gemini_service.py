import os
import sys
from google import genai
from google.genai import types

# 1. 強制引入你的本地安全閥
from security_hook import execute_pre_command_hook

def run_distillation(user_prompt: str) -> str:
    # 2. 【核心攔截點】在送往雲端前，優先跑本地 HOOK 審查
    if not execute_pre_command_hook(user_prompt):
        print("🛑 [SYSTEM] 偵測到未授權之高風險操作，程序強制終止。")
        sys.exit(1)

    # 3. 檢查環境變數
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY environment variable not set.", file=sys.stderr)
        sys.exit(1)
        
    client = genai.Client(api_key=api_key)
    
    user_md_path = os.path.expanduser("~/.hermes/memories/USER.md")
    if os.path.exists(user_md_path):
        with open(user_md_path, "r", encoding="utf-8") as f:
            system_instruction = f.read()
    else:
        system_instruction = "You are a helpful assistant."

    config = types.GenerateContentConfig(
        system_instruction=system_instruction,
        temperature=0.2,
    )

    try:
        # 4. 增加連線實證 Log
        print("🔗 [NETWORK] 正在將系統參數與 Prompt 打包送往 Google Gemini 雲端反應釜...")
        
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_prompt,
            config=config,
        )
        print("✅ [NETWORK] 雲端精餾完成，成功拉回產物。")
        return response.text
    except Exception as e:
        return f"Pipeline Error: {str(e)}"

if __name__ == "__main__":
    # 第二次試車：使用安全 Prompt 測試雲端串接
    test_prompt = "報告目前的作業堆與轉學考進度，測試雙軌思維運作。"
    print(run_distillation(test_prompt))
