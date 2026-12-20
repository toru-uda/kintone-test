# VSCode + Github Copilot から kintone を操作

## 概要

このプロジェクトは VSCOde + Github Copilot から kintone を操作するテストです。
kintone の操作は以下の方針とします。

- 原則として MCP サーバー経由でアクセス
- REST API を直接利用しない
- 添付ファイルの操作はスクリプトを利用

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
- `.vscode/mcp.json/example` をコピーし、`.vscode/mcp.json` を作成
- `.vscode/mcp.json` の URL や認証情報を書き換え

### 動作確認

Copilot チャットで以下を入力

```
/mcp list
```

MCP servers に kintone が表示されていたら、以下のように問い合わせできる

```
kintone のアプリ一覧とそれぞれのレコード件数を出力してください。
```


## スクリプト

- MCP サーバーではファイルがアップロードできないため、添付ファイル操作用のスクリプト `kintone_file.py` を準備
  - 本プロジェクトではダウンロードも同スクリプトを利用

### 準備
- python3 をインストールしておくこと

- `.env.example` をコピーし、`.env` を作成
- `.env` の URL や認証情報を書き換え

## 補足

### MCP サーバー

- 本プロジェクトでは MCP サーバーを docker で起動している
  - npm パッケージを使う場合は Node.js インストールと `mcp.json` 変更が必要
    - 例）[kintone MCPサーバーを VS Code で使う](https://qiita.com/yukataoka/items/a6c21735ee680760fc5d)
- 本プロジェクトではユーザー名・パスワードで認証している
  - API トークンを利用することも可能
    - [設定-設定オプション一覧](https://github.com/kintone/mcp-server#%E8%A8%AD%E5%AE%9A%E3%82%AA%E3%83%97%E3%82%B7%E3%83%A7%E3%83%B3%E4%B8%80%E8%A6%A7)
