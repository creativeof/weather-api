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
  pytest
  ```

## ディレクトリ構成（予定）
`design.md` に基づく想定構成です。
```
app/
  main.py
  config.py
  routers/
  services/
  schemas/
  errors.py

tests/
  test_weather.py
  test_forecast.py
```

## 実装ステップ
進行状況は `task.md` で管理します。フェーズごとの要件は `requirements.md` を参照してください。

## 注意事項
- `.env` はローカル専用で、実際のAPIキーはコミットしないでください。
- 新しい依存関係は必ず `requirements.txt` に追記してください（手動 `pip install` は不可）。
