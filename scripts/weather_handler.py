import os
import sys
import requests
from dotenv import load_dotenv

load_dotenv(os.path.expanduser('~/.hermes/.env'))
CWA_API_KEY = os.getenv('CWA_API_KEY')

def get_weather(location="苗栗市"):
    if not CWA_API_KEY:
        return "❌ 錯誤：找不到中央氣象署 CWA_API_KEY，請檢查環境變數配置。"
    
    # 採用氣象署開放資料的「一般天氣預報-今明36小時天氣預報」
    url = "https://opendata.cwa.gov.tw/api/v1/rest/datastore/F-C0032-001"
    params = {
        "Authorization": CWA_API_KEY,
        "format": "JSON",
        "locationName": "苗栗縣"
    }
    
    try:
        r = requests.get(url, params=params, timeout=10)
        if r.status_code == 200:
            data = r.json()
            location_data = data['records']['location'][0]
            weather_elements = location_data['weatherElement']
            
            # 提取第一個時段的天氣現象 (Wx) 與 溫度 (MinT, MaxT)
            wx = weather_elements[0]['time'][0]['parameter']['parameterName']
            pop = weather_elements[1]['time'][0]['parameter']['parameterName'] # 降雨機率
            min_t = weather_elements[2]['time'][0]['parameter']['parameterName']
            max_t = weather_elements[4]['time'][0]['parameter']['parameterName']
            
            return f"【中央氣象署預報】\n📍 區域：苗栗縣\n☁️ 天氣現況：{wx}\n🌧️ 降雨機率：{pop}%\n🌡️ 溫度區間：{min_t}°C - {max_t}°C"
        else:
            return f"❌ 氣象局 API 回傳異常，狀態碼：{r.status_code}"
    except Exception as e:
        return f"❌ 串接氣象局時發生系統異常: {e}"

if __name__ == "__main__":
    print(get_weather())
