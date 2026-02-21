# FastAPI天気情報API

OpenWeatherMapを利用したローカル向け天気情報APIの開発リポジトリです。段階的に機能を追加し、FastAPIとテストの基本を学ぶことを目的にしています。詳細仕様は `requirements.md` と `design.md` を参照してください。

## 目的
- シンプルな天気APIをFastAPIで構築する
- 段階的な実装とテストの流れを学ぶ
- 外部APIとの連携・エラーハンドリングを習得する

## 前提
- Python 3.11
- OpenWeatherMap APIキー（`.env` に設定）

## セットアップ
1. 仮想環境を作成・有効化
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```
2. 依存関係をインストール
   ```bash
   pip install -r requirements.txt
   ```
3. 環境変数を設定
   ```bash
   cp .env.example .env
   ```
   `.env` に `OPENWEATHERMAP_API_KEY` を設定してください。

## 開発コマンド
- 開発サーバー起動
  ```bash
  uvicorn app.main:app --reload
  ```
- テスト実行
  ```bash
  pytest -q
  ```

## 実装済み機能（Step1〜Step7）
- 天気取得
  - `GET /weather/tokyo`
  - `GET /weather/{city}`（`tokyo`, `osaka`, `sapporo`, `nagoya`, `fukuoka`）
  - `GET /weather?city=...&lang=...`
- 複数都市比較
  - `POST /weather/compare`
- 5日間予報（3時間刻み）
  - `GET /forecast/{city}?cnt=...`
  - `GET /forecast?city=...&lang=...&cnt=...`

## API 利用例
```bash
# current weather
curl "http://127.0.0.1:8000/weather/tokyo"
curl "http://127.0.0.1:8000/weather?city=London&lang=en"

# forecast
curl "http://127.0.0.1:8000/forecast/tokyo?cnt=8"
curl "http://127.0.0.1:8000/forecast?city=London&lang=en&cnt=8"

# compare
curl -X POST "http://127.0.0.1:8000/weather/compare" \
  -H "Content-Type: application/json" \
  -d '{"cities":["Tokyo","Osaka","NoSuchCity"],"lang":"en"}'
```

## エラーレスポンス形式
例外系は以下の統一形式で返します。
```json
{
  "error": "city_not_found",
  "message": "city not found: Tokyo",
  "detail": {
    "city": "Tokyo",
    "status_code": 404
  }
}
```

主な `error` コード:
- `unknown_city`
- `request_validation_error`
- `city_not_found`
- `external_api_error`
- `invalid_parameter`

## ディレクトリ構成（現状）
```
app/
  main.py
  config.py
  errors.py
  routers/
    weather.py
    forecast.py
  services/
    openweather.py
  schemas/
    weather.py
    forecast.py
    comparison.py
    error.py

tests/
  test_weather.py
  test_forecast.py
```

## 実装ステップ
進行状況は `task.md` で管理します。フェーズごとの要件は `requirements.md` を参照してください。

## 注意事項
- `.env` はローカル専用で、実際のAPIキーはコミットしないでください。
- 新しい依存関係は必ず `requirements.txt` に追記してください（手動 `pip install` は不可）。
