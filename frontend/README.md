# Pal Items Frontend

Constructed by

- Vue3 (composition api)
- TypeScript
- TailwindCSS

## Installation

### Preparation

Requirements:

- nodeJS >= 22.X

### Install Packages

Install npm packages

```bash
# At project root dir
cd (project_root/)frontend
npm install
```

## Setup for Local Deployment

### Set config file and Edit

```bash
cd (project_root_dir/)frontend
cp src/configs/config.json.sample src/config/config.json
cp src/configs/firebase-app-sdk-config.json.sample src/configs/firebase-app-sdk-config.json
vi src/configs/config.json
vi src/configs/firebase-app-sdk-config.json
```

### Run

```bash
cd (project_root_dir/)frontend
npm run dev
```

## Project Layout

```bash
frontend/
├── package.json
├── index.html            # ビルド時に public ディレクトリにコピーされるテンプレート
├── tsconfig.json
├── vite.config.ts
├── public/               # ビルドしたファイルの配置先
├── static/               # ビルド時にpublicディレクトリにコピーされる静的ファイル
└── src/
    ├── main.ts             # エントリポイント
    ├── App.vue             # ルートコンポーネント
    ├── router/             # ルーティング関連
    │   ├── routes.ts         # ルート定義
    │   └── index.ts          # BeforeEachなどの設定
    ├── layouts             # レイアウトコンポーネント
    │   └── MainLayout.vue
    ├── views/              # 画面コンポーネント。ルーティングの受け、レイアウト・メタ情報のみ扱う(API呼び出しロジックは含まない)
    │   └── ...
    ├── components/         # コンポーネント
    │   ├── atoms/            # Atoms コンポーネント: 基本単体の表示要素のみ
    │   ├── molecules/        # Molecules コンポーネント: 複数の表示要素で構成。API呼び出しロジックは含まない
    │   └── organisms/        # Organisms コンポーネント: 現状API呼び出しロジックを含んでいる(プロジェクト構成再考中)
    ├── composables/        # Vue の再利用可能なロジックをまとめる
    │   └── ...
    ├── stores/             # 状態管理を伴う Vue のロジックをまとめる
    │   └── ...
    ├── apis/               # API 関連をまとめる
    │   ├── client.ts       # APIの共通設定・クライアント
    │   └── ...
    ├── i18n                # 国際化辞書ファイル
    │   └── ...
    ├── utils/              # ユーティリティ関数(他プロジェクトでも再利用可能なもの)
    │   └── ...
    ├── lib/                # プロジェクト固有の共通関数(他プロジェクトでは再利用しないもの)
    │   └── ...
    ├── configs/            # 各種設定ファイル
    │   ├── config.json       # アプリケーション設定ファイル
    │   └── firebase-app-sdk-config.json  # Firebase 設定ファイル
    ├── types               # 型定義
    │   └── ...
    └── fontawesome.ts      # FontAwesome アイコン設定
```
