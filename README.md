# VS Code + GitHub Copilot から kintone を操作

## 概要

このプロジェクトは VS Code + GitHub Copilot から kintone を操作するテストです。
kintone の操作は以下の方針とします。

- 原則として MCP サーバー経由でアクセス
- REST API の直接利用は添付ファイル操作用の `kintone_files.py` に限定
- 添付ファイルのアップロード・レコードへの追加・ダウンロードにはこのスクリプトを利用

Linux でしか動作確認していないので、他 OS を利用する場合は適宜ファイルを修正してください。

## ファイル構成

```text
.
├── .env.example
├── .gitignore
├── .vscode/
│   └── mcp.json.example
├── AGENTS.md
├── README.md
├── SKILL.md
└── kintone_files.py
```

## MCP サーバー

- [公式ローカルMCPサーバー](https://github.com/kintone/mcp-server) を利用

### 準備

1. Docker をインストールして起動します。
2. `.vscode/mcp.json.example` をコピーして `.vscode/mcp.json` を作成します。
3. `.vscode/mcp.json` の `env` に接続先 URL（`KINTONE_BASE_URL`）、ユーザー名（`KINTONE_USERNAME`）、パスワード（`KINTONE_PASSWORD`）を設定します。

### 動作確認

Copilot チャットで以下を入力

```
/mcp list
```

MCP servers に kintone が表示されていたら、以下のように問い合わせできる

```
kintone のアプリ一覧とそれぞれのレコード件数を出力してください。
```

## 添付ファイル操作用スクリプト

`kintone_files.py` は kintone REST API を直接呼び出します。MCP サーバー経由の操作に限定する場合は使用しません。

### 準備

Python 3 をインストールし、スクリプトを実行する Python 環境に `requests` をインストールします。

```bash
python3 -m pip install requests
```

スクリプトの接続先と認証情報は、MCP サーバーの `.vscode/mcp.json` とは別に設定します。

1. `.env.example` をコピーして、`kintone_files.py` と同じディレクトリに `.env` を作成します。
2. `KINTONE_BASE_URL` に接続先 URL を設定します。
3. 次のいずれかの方法で認証情報を設定します。
   - API トークン認証（設定例の初期状態）では、`KINTONE_API_TOKEN` にトークンを設定します。
   - ユーザー名・パスワード認証では、`KINTONE_API_TOKEN` の行を削除し、`KINTONE_USERNAME` と `KINTONE_PASSWORD` の行のコメントを外して値を設定します。

同名の環境変数がある場合は、環境変数の値が `.env` より優先されます。

### 使い方

実行前の確認事項や操作ごとのコマンド例は [SKILL.md](SKILL.md) を参照してください。

## 補足

### MCP サーバー

- 本プロジェクトでは MCP サーバーを Docker で起動している
  - npm パッケージを使う場合は Node.js インストールと `mcp.json` 変更が必要
    - 例）[kintone MCPサーバーを VS Code で使う](https://qiita.com/yukataoka/items/a6c21735ee680760fc5d)
- 本プロジェクトではユーザー名・パスワードで認証している
  - API トークンを利用することも可能
    - [設定-設定オプション一覧](https://github.com/kintone/mcp-server#%E8%A8%AD%E5%AE%9A%E3%82%AA%E3%83%97%E3%82%B7%E3%83%A7%E3%83%B3%E4%B8%80%E8%A6%A7)

### API トークンの利用

- API トークンを発行した場合は、「保存」後に「アプリを更新」する必要あり
  - 「アプリを更新」しないと発行した API トークンは利用できない（エラーになる）
    - 参考）[「指定したAPIトークンは、アプリで生成されたトークンと異なります。」とエラーが出ます](https://scheduler-faq.zendesk.com/hc/ja/articles/4409850682255--%E6%8C%87%E5%AE%9A%E3%81%97%E3%81%9FAPI%E3%83%88%E3%83%BC%E3%82%AF%E3%83%B3%E3%81%AF-%E3%82%A2%E3%83%97%E3%83%AA%E3%81%A7%E7%94%9F%E6%88%90%E3%81%95%E3%82%8C%E3%81%9F%E3%83%88%E3%83%BC%E3%82%AF%E3%83%B3%E3%81%A8%E7%95%B0%E3%81%AA%E3%82%8A%E3%81%BE%E3%81%99-%E3%81%A8%E3%82%A8%E3%83%A9%E3%83%BC%E3%81%8C%E5%87%BA%E3%81%BE%E3%81%99)
