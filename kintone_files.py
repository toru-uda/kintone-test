#!/usr/bin/env python3
"""kintone REST API 専用。通常スペース用。Python 3 + requests。
KINTONE_BASE_URL と KINTONE_API_TOKEN をスクリプトと同じフォルダーの .env または環境変数に設定。
トークンの代わりに KINTONE_USERNAME と KINTONE_PASSWORD も使用可能。
"""
import argparse, base64, mimetypes, os, re, sys, tempfile
from pathlib import Path
import requests

def require(ok, message):
    if not ok:
        raise ValueError(message)

def log(message):
    print(message, file=sys.stderr)

def load_config():
    """1行1項目。値中の # や $ はそのまま扱い、環境変数を優先する。"""
    path = Path(__file__).resolve().with_name('.env')
    keys = {'KINTONE_BASE_URL', 'KINTONE_API_TOKEN', 'KINTONE_USERNAME', 'KINTONE_PASSWORD'}
    config = {}
    try:
        lines = path.read_text(encoding='utf-8-sig').splitlines()
    except FileNotFoundError:
        lines = []
    for number, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        if line.startswith('export '):
            line = line[7:].lstrip()
        key, sep, value = line.partition('=')
        key, value = key.strip(), value.strip()
        if key not in keys:
            continue
        require(sep, f'.env の {number} 行目に = がありません')
        if value.startswith(("'", '"')):
            require(len(value) >= 2 and value[-1] == value[0],
                    f'.env の {number} 行目の引用符を確認してください')
            value = value[1:-1]
        config[key] = value
    config.update({key: os.environ[key] for key in keys if key in os.environ})
    return config

def api(env, method, resource, **kwargs):
    base = env.get('KINTONE_BASE_URL', '').rstrip('/')
    require(re.fullmatch(r'https://[a-zA-Z0-9-]+[.]cybozu[.]com', base),
            'KINTONE_BASE_URL に https://サブドメイン.cybozu.com を指定してください')
    if env.get('KINTONE_API_TOKEN'):
        headers = {'X-Cybozu-API-Token': env['KINTONE_API_TOKEN']}
    else:
        user, password = env.get('KINTONE_USERNAME'), env.get('KINTONE_PASSWORD')
        require(user and password, 'APIトークンまたはユーザー名・パスワードが必要です')
        headers = {'X-Cybozu-Authorization': base64.b64encode(f'{user}:{password}'.encode()).decode()}
    path = f'/k/v1/{resource}.json'
    log(f'[REST API] {method} {path}')
    try:
        r = requests.request(method, base+path, headers=headers, timeout=(10,120),
                             allow_redirects=False, **kwargs)
    except requests.RequestException as exc:
        raise RuntimeError(f'通信失敗 {type(exc).__name__}。再実行前に登録状態を確認してください') from None
    if r.status_code != 200:
        with r:
            try:
                code = r.json().get('code','')
            except ValueError:
                code = ''
            raise RuntimeError(f'HTTP {r.status_code} {code}。再実行前に登録状態を確認してください')
    return r

def get_files(env, a):
    with api(env,'GET','record',params={'app':a.app,'id':a.record}) as response:
        row = response.json()['record']
    require(row.get(a.field,{}).get('type')=='FILE','添付欄のフィールドコード・閲覧権限を確認してください')
    return row[a.field]['value'], int(row['$revision']['value'])

def run(a, env):
    if a.action=='upload':
        mime = mimetypes.guess_type(a.file.name)[0] or 'application/octet-stream'
        with a.file.open('rb') as f, api(env,'POST','file',files={'file':(a.file.name,f,mime)}) as r:
            print(r.json()['fileKey'])
        return

    if a.action=='attach':
        key = a.key or sys.stdin.readline().strip()
        require(key,'アップロード時のfileKeyが必要です')
        files, rev = get_files(env,a)
        values = [{'fileKey':f['fileKey']} for f in files]
        values.append({'fileKey':key})
        payload = dict(app=a.app,id=a.record,revision=rev,record={a.field:{'value':values}})
        with api(env,'PUT','record',json=payload) as r:
            updated = int(r.json()['revision'])
        log(f'更新完了 revision={updated}')
        current, revision = get_files(env,a)
        require(revision==updated and len(current)==len(files)+1,
                '更新後の照合ができません。再実行前に対象レコードを確認してください')
        print(f'添付確認済み {len(current)}件')
        return

    require(not a.output.exists(),'保存先が既に存在します')
    files, _ = get_files(env,a)
    require(1<=a.index<=len(files),f'添付は{len(files)}件です。番号を確認してください')
    f = files[a.index-1]
    with tempfile.TemporaryDirectory(dir=a.output.parent) as tmp:
        stage = Path(tmp)/'download'
        with api(env,'GET','file',params={'fileKey':f['fileKey']},stream=True) as r, stage.open('xb') as out:
            for chunk in r.iter_content(65536):
                out.write(chunk)
        require(stage.stat().st_size==int(f['size']),'保存ファイルのサイズが不一致です')
        os.link(stage,a.output)
    print(a.output)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action',required=True)
    for name,desc in [('upload','RESTで一時アップロードしfileKeyを出力'),
                      ('attach','既存の添付に追加'),
                      ('download','ダウンロード')]:
        p = sub.add_parser(name,help=desc)
        if name=='upload':
            p.add_argument('file',type=Path)
        else:
            p.add_argument('--app',type=int,required=True)
            p.add_argument('--record',type=int,required=True)
            p.add_argument('--field',required=True,help='添付ファイルのフィールドコード')
            if name=='attach':
                p.add_argument('--key',help='省略時は標準入力からfileKeyを読み取り')
            else:
                p.add_argument('--index',type=int,default=1,help='添付順、1から開始')
                p.add_argument('output',type=Path)
    a = parser.parse_args()
    run(a, load_config())

if __name__=='__main__':
    try:
        main()
    except Exception as exc:
        log(f'エラー {exc}')
        sys.exit(1)
