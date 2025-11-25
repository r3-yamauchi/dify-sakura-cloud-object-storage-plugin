# sakura_cloud_object_storage

**作成者:** r3-yamauchi  
**バージョン:** 0.0.1  
**タイプ:** tool

[English](../README.md) | 日本語

## 説明

このプラグインは、Difyワークフローやエージェントからさくらのクラウド オブジェクトストレージとやり取りするためのツールを提供します。さくらのクラウド オブジェクトストレージは、S3互換のオブジェクトストレージサービスで、大量の非構造化データを保存・提供できます。

[![Ask DeepWiki](https://deepwiki.com/badge.svg)](https://deepwiki.com/r3-yamauchi/dify-sakura-cloud-object-storage-plugin)

## 概要

Sakura Cloud Object Storage Toolsプラグインは、Difyアプリケーションがプラットフォーム内で直接ファイルをアップロード、ダウンロード、管理できるようにする複数のツールを提供します。

含まれるツール:
- **Upload File** – ワークフローノードからバケットにファイルをアップロード
- **Download File** – バケットからワークフローノードにファイルをダウンロード
- **S3 Operator** – オブジェクトへのテキストの読み書き
- **List Buckets** – アカウント内のすべてのバケットを一覧表示
- **Create Bucket** – アカウントに新しいバケットを作成
- **List Objects** – バケット内のオブジェクトを一覧表示（フィルタリング対応）
- **Delete Object** – バケットからオブジェクトを削除
- **Get Object Metadata** – オブジェクトのメタデータを取得

## 機能

### Upload File
先行ノードから受け取ったファイルをさくらのクラウド オブジェクトストレージのバケットにアップロードします。以下の機能をサポート:
- カスタムオブジェクトキー
- 自動コンテンツタイプ検出

### Download File
バケットからファイルをダウンロードし、ワークフローでバイナリデータとして利用可能にします。以下を返却:
- ファイルバイナリデータ
- ファイルメタデータ

### S3 Operator
オブジェクトへのテキストの読み書きを行います。以下の機能をサポート:
- 読み込み操作（テキストコンテンツまたは署名付きURLを返却）
- 書き込み操作（UTF-8テキストをアップロード）
- 両操作でのオプションの署名付きURL生成

### List Buckets
アカウント内のすべてのバケットを一覧表示します。以下を返却:
- バケット名

### Create Bucket
アカウントに新しいバケットを作成します。

### List Objects
バケット内のオブジェクトを一覧表示します。以下の機能をサポート:
- プレフィックスフィルタリング

### Delete Object
バケットからオブジェクトを削除します。

### Get Object Metadata
オブジェクトのメタデータを取得します。以下を返却:
- コンテンツタイプ、サイズ、最終更新日時、ETagなど

## セットアップ

### 前提条件
- さくらのクラウド アカウント
- さくらのクラウド オブジェクトストレージ APIキー（Access Key IDとSecret Access Key）
- エンドポイントURL（デフォルト: `https://s3.isk01.sakurastorage.jp`）
- リージョン名（デフォルト: `jp-north-1`）

### インストール
1. Difyインスタンスにプラグインをインストール
2. （任意）プロバイダーに認証情報を設定:
   - Access Key ID（任意）
   - Secret Access Key（任意）
   - Endpoint URL（任意。デフォルトは `https://s3.isk01.sakurastorage.jp`）
   - Region Name（任意。デフォルトは `jp-north-1`）

**注意**: プロバイダーの認証情報はすべて任意です。各ツールにも `access_key_id`、`secret_access_key`、`endpoint_url`、`region_name` のパラメータがあり、実行ごとに上書きできます。

### 認証情報の取得

1. [さくらのクラウド コントロールパネル](https://secure.sakura.ad.jp/cloud/)にログイン
2. **オブジェクトストレージ** に移動
3. 新しいAPIキー（Access Key IDとSecret Access Key）を作成
4. エンドポイントURL（通常は `s3.isk01.sakurastorage.jp`）とリージョン（`jp-north-1`）を確認

### Difyで設定

1. Difyで、**Settings** → **Plugins** → **Tool Providers** に移動
2. **Sakura Cloud Object Storage Tools** を見つけて **Configure**（または **Add**）をクリック
3. 以下の認証情報を入力:
   - **Access Key ID**
   - **Secret Access Key**
   - **Endpoint URL**
   - **Region Name**
4. **Save** をクリックして、認証情報が正しく動作することを確認

### 資格情報の上書きと優先順位

ツール実行時の資格情報は以下の順で解決されます:
1. ワークフロー/エージェントで指定したツールパラメータ（`access_key_id` など）
2. プロバイダー設定で登録した値
3. ビルトインのデフォルト（`endpoint_url = https://s3.isk01.sakurastorage.jp`、`region_name = jp-north-1`）

Access Key ID と Secret Access Key は 1 または 2 のどちらかで必ずセットで指定してください。Endpoint URL と Region Name は指定がなくてもデフォルトが使われます。

## 使用方法

### Upload File (`file_uploader`)
ファイルをアップロード:
- **bucket_name**: バケット名
- **file**: アップロードするファイル（ワークフローノードから）
- **object_key** (任意): カスタムオブジェクトキー

### Download File (`file_download`)
ファイルをダウンロード:
- **bucket_name**: バケット名
- **object_key**: ダウンロードするオブジェクトキー

### S3 Operator (`operator`)
テキストの読み書き:
- **s3_uri**: `s3://bucket/key` 形式のS3 URI
- **operation_type**: `read` または `write`
- **text_content** (write時): 書き込むテキスト内容
- **generate_presign_url** (任意): 署名付きURLを生成
- **presign_expiry** (任意): 署名付きURLの有効期限（秒）

### List Buckets (`bucket_list`)
すべてのバケットを一覧表示:
- パラメータ不要

### Create Bucket (`bucket_create`)
新しいバケットを作成:
- **bucket_name**: 新しいバケットの名前

### List Objects (`object_list`)
バケット内のオブジェクトを一覧表示:
- **bucket_name**: バケット名
- **prefix** (任意): プレフィックスでオブジェクトをフィルタリング

### Delete Object (`object_delete`)
オブジェクトを削除:
- **bucket_name**: バケット名
- **object_key**: 削除するオブジェクトキー

### Get Object Metadata (`object_metadata`)
オブジェクトのメタデータを取得:
- **bucket_name**: バケット名
- **object_key**: オブジェクトキー

## URI形式

`operator` ツールは `s3://bucket/key` 形式のURIを受け付けます。

## プライバシーポリシー

このプラグインがデータをどのように処理するかについては、`PRIVACY.md` を参照してください。
