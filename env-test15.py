from flask import Flask, render_template_string
from datetime import datetime, timezone, timedelta
import requests

app = Flask(__name__)

data = {
    'datetime': '',
    'datetime_P': '',
    'datetime_TP': '',
    'temperature': '',
    'humidity': '',
    'pressure': '',
    'Power': '', 
    'T_Power': '',
    'temp_color': '',
    'humidity_color': '',
    'pressure_color': ''
}

# HTMLテンプレート
template = """
<!DOCTYPE html>
<html>
<head>
    <title>環境データ</title>
    <meta http-equiv="refresh" content="30">
    <style>
        body { text-align: center; font-family: Arial, sans-serif; }
        h1 { font-size: 40pt; }
        h2 { font-size: 30pt; }
        .data-line, .single-line { display: flex; justify-content: center; margin: 20px; font-size: 24pt; }
        .square-container { display: flex; justify-content: center; margin-top: 30px; }
        .square { width: 150px; height: 150px; border: 2px solid white; margin: 0 20px; display: flex; align-items: center; justify-content: center; font-size: 30pt; color: white; }
    </style>
</head>
<body>
    <h1>環境データ</h1>
    <h2>{{ datetime }}</h2>
    <div class="data-line" style="gap: 80px;">
        <div>電力値: {{ Power }} W </div>
        <div> 30分積算電力: {{ T_Power }} kWh</div>
    </div>
    <div class="data-line">
        <div>温度: {{ temperature }} ℃</div>
        <div style="margin: 0 50px;">湿度: {{ humidity }} %</div>
        <div>気圧: {{ pressure }} hPa</div>
    </div>
    <div class="square-container">
        <div class="square" style="background-color: {{ temp_color }};">{{ temperature }}</div>
        <div class="square" style="background-color: {{ humidity_color }};">{{ humidity }}</div>
        <div class="square" style="background-color: {{ pressure_color }};">{{ pressure }}</div>
    </div>
</body>
</html>
"""

def get_temperature_color(temp):
    try:
        t = float(temp)
        r = int((t / 40.0) * 255)
        b = int(255 - (t / 40.0) * 255)
        g = 0
        return f'rgb({r},{g},{b})'
    except Exception:
        return 'white'

def get_humidity_color(humidity):
    try:
        t = float(humidity)
        r = int((t / 100.0) * 255)
        b = 0
        g = int(255 - (t / 100.0) * 255)
        return f'rgb({r},{g},{b})'
    except Exception:
        return 'white'

def get_pressure_color(pressure):
    try:
        p = float(pressure)
        ratio = (p - 950) / (1100 - 950)
        r = int(255 * (1 - ratio))
        b = int(255 * ratio)
        g = 0
        return f'rgb({r},{g},{b})'
    except Exception:
        return 'white'

def fetch_data():
    try:
        # 環境データ
        response = requests.get(
            'https://ambidata.io/api/v2/channels/61568/data?readKey=d4fd7e76e6538be5&limit=1'
        )
        if response.status_code == 200:
            res_json = response.json()
            if len(res_json) > 0:
                latest = res_json[0]
                created_utc = latest.get('created', '')
                data['temperature'] = latest.get('d1', '(取得失敗)')
                data['humidity'] = latest.get('d2', '(取得失敗)')
                data['pressure'] = latest.get('d3', '(取得失敗)')
                data['temp_color'] = get_temperature_color(data['temperature'])
                data['humidity_color'] = get_humidity_color(data['humidity'])
                data['pressure_color'] = get_pressure_color(data['pressure'])
                
                if created_utc:
                    dt_utc = datetime.strptime(created_utc, '%Y-%m-%dT%H:%M:%S.%fZ')
                    dt_jst = dt_utc.replace(tzinfo=timezone.utc).astimezone(timezone(timedelta(hours=9)))
                    data['datetime'] = dt_jst.strftime('%Y/%m/%d %H:%M:%S')
                else:
                    data['datetime'] = '(取得失敗)'
               
            else:
                data['datetime'] = '(データなし)'
                data['temperature'] = '(データなし)'
                data['humidity'] = '(データなし)'
                data['pressure'] = '(データなし)'
        else:
            print("環境データAPIリクエスト失敗")

        # 電力値データ
        response = requests.get(
            'https://ambidata.io/api/v2/channels/88495/data?readKey=8408fb3c496533be&limit=1'
        )
        if response.status_code == 200:
            res_json = response.json()
            if len(res_json) > 0:
                latest = res_json[0]
                data['Power'] = latest.get('d1', '(取得失敗)')
                created_utc = latest.get('created', '')
                if created_utc:
                    dt_utc = datetime.strptime(created_utc, '%Y-%m-%dT%H:%M:%S.%fZ')
                    dt_jst = dt_utc.replace(tzinfo=timezone.utc).astimezone(timezone(timedelta(hours=9)))
                    data['datetime_P'] = dt_jst.strftime('%Y/%m/%d %H:%M:%S')
                else:
                    data['datetime_P'] = '(取得失敗)'
            else:
                data['datetime_P'] = '(データなし)'
                data['Power'] = '(データなし)'
        else:
            print("電力値APIリクエスト失敗")

        # 積算電力データ
        response = requests.get(
            'https://ambidata.io/api/v2/channels/90518/data?readKey=0e048b4cdf00c493&limit=1'
        )
        if response.status_code == 200:
            res_json = response.json()
            if len(res_json) > 0:
                latest = res_json[0]
                data['T_Power'] = latest.get('d1', '(取得失敗)')
                created_utc = latest.get('created', '')
                if created_utc:
                    dt_utc = datetime.strptime(created_utc, '%Y-%m-%dT%H:%M:%S.%fZ')
                    dt_jst = dt_utc.replace(tzinfo=timezone.utc).astimezone(timezone(timedelta(hours=9)))
                    data['datetime_TP'] = dt_jst.strftime('%Y/%m/%d %H:%M:%S')
                else:
                    data['datetime_TP'] = '(取得失敗)'
            else:
                data['datetime_TP'] = '(データなし)'
                data['T_Power'] = '(データなし)'
        else:
            print("積算電力APIリクエスト失敗")

    except Exception as e:
        print(f"データ取得エラー: {e}")

@app.route('/')
def index():
    fetch_data()
    return render_template_string(template, **data)

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'run':
        app.run(host='0.0.0.0', port=8080, debug=False)
    else:
        print("Flaskアプリを起動するには 'python filename.py run' と入力してください。")
