import sys

# 1. 定義危險反應物 (Dangerous Reagents)
DANGER_KEYWORDS = [
    "delete", "rm -rf", "overwrite", "修改corpus", 
    "clear output", "刪除原始文本", "覆寫"
]

def execute_pre_command_hook(user_input: str) -> bool:
    """
    執行前置攔截閥。
    回傳 True 代表安全，允許反應繼續；回傳 False 代表攔截並終止。
    """
    # 轉為小寫進行模糊比對 (Sensitivity Analysis)
    normalized_input = user_input.lower()
    
    # 2. 觸發條件檢查 (Trigger Condition)
    is_dangerous = any(keyword in normalized_input for keyword in DANGER_KEYWORDS)
    
    if is_dangerous:
        print("\n" + "="*50)
        print("🚨 [SAFETY HOOK TRIGGERED] 偵測到高風險操作！")
        print(f"危險輸入：\"{user_input}\"")
        print("="*50)
        
        # 3. 人工介入確認 (Manual Override)
        try:
            choice = input("⚠️  確認要執行此操作？[y/N]: ").strip().lower()
            if choice == 'y':
                print("🔓 [HOOK] 使用者手動授權，釋放安全閥，繼續反應...\n")
                return True
            else:
                print("🛑 [HOOK] 操作已被安全閥強行攔截 (Aborted)。\n")
                return False
        except (KeyboardInterrupt, EOFError):
            print("\n🛑 [HOOK] 偵測到異常中斷，系統自動鎖死。\n")
            return False
            
    return True # 低風險，安全釋放

if __name__ == "__main__":
    # 測試 HOOK 運作
    test_input = "幫我刪除原始文本 corpus 中的資料"
    if execute_pre_command_hook(test_input):
        print("反應成功執行。")
    else:
        print("製程安全終止。")
