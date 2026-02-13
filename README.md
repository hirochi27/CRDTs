# CRDTs (Conflict-free Replicated Data Types)

CRDTをPythonでフルスクラッチ実装した。


## 実装済みのCRDT
- set
- graph
- counter

### Counter
- **State-based (`AddOnlyStateCounter`)** - プロセスごとのカウンタベクトルを持ち、`merge`で各要素のmax/minを取る
- **Op-based (`AddOnlyOpCounter`)** - 操作（加算値）をそのまま他プロセスに送信・適用する

### Set
- **State-based (`AddOnlySet`)** - 追加用と削除用の2つのセットを持ち、`merge`で和集合を取る
- **Op-based (`AddOnlyOpSet`)** - 各要素の追加/削除を参照カウントで管理する

### Graph
- **State-based (`AddOnlyGraph`)** - 頂点・辺をセットとして管理
- **Op-based (`AddOnlyOpGraph`)** - 頂点と辺それぞれを参照カウントで管理し、追加/削除に対応

- Setと実装方法はあまり変わらない

## 使い方
各デモは3つのプロセス（ポート 8000, 8001, 8002）を前提

```

グラフでは以下のコマンドで頂点・辺を操作できます:

```
top A          # 頂点Aを追加
side A B       # 辺A-Bを追加
-top A         # 頂点Aを削除
-side A B      # 辺A-Bを削除
```

