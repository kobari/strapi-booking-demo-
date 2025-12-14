# Strapi セットアップガイド

このドキュメントでは、予約管理システムのための Strapi の準備手順を説明します。

## 目次

1. [Strapi のインストール](#1-strapi-のインストール)
2. [コンテンツタイプの作成](#2-コンテンツタイプの作成)
3. [API トークンの作成](#3-api-トークンの作成)
4. [API 権限の設定](#4-api-権限の設定)
5. [TimeSlot 自動生成バッチの実装](#5-timeslot-自動生成バッチの実装)

---

## 1. Strapi のインストール

### 1.1 新規プロジェクトの作成

```bash
# Strapi プロジェクトを作成
npx create-strapi-app@latest strapi-backend --quickstart

# または PostgreSQL を使用する場合
npx create-strapi-app@latest strapi-backend
```

### 1.2 開発サーバーの起動

```bash
cd strapi-backend
npm run develop
```

ブラウザで `http://localhost:1337/admin` にアクセスし、管理者アカウントを作成します。

---

## 2. コンテンツタイプの作成

Strapi 管理画面で、以下のコンテンツタイプを作成します。

### 2.1 Store（店舗）

**Content-Type Builder** → **Create new collection type** → `store`

| フィールド名 | タイプ | 必須 | 詳細 |
|------------|-------|------|------|
| name | Text | ✓ | 店舗名 |
| address | Text | ✓ | 住所 |
| open_time | Time | ✓ | 開店時刻 |
| close_time | Time | ✓ | 閉店時刻 |

**Advanced Settings:**
- API ID (Singular): `store`
- API ID (Plural): `stores`

---

### 2.2 Staff（スタッフ）

**Content-Type Builder** → **Create new collection type** → `staff`

| フィールド名 | タイプ | 必須 | 詳細 |
|------------|-------|------|------|
| name | Text | ✓ | スタッフ名 |
| store | Relation | ✓ | Store (Many to One) |
| working_days | JSON | - | 勤務曜日の設定 |

**Relation 設定:**
- Staff (Many) → Store (One)

**working_days の例:**
```json
{
  "monday": true,
  "tuesday": true,
  "wednesday": true,
  "thursday": true,
  "friday": true,
  "saturday": false,
  "sunday": false
}
```

---

### 2.3 Menu（メニュー）

**Content-Type Builder** → **Create new collection type** → `menu`

| フィールド名 | タイプ | 必須 | 詳細 |
|------------|-------|------|------|
| name | Text | ✓ | メニュー名 |
| duration_min | Number (integer) | ✓ | 所要時間（分）|
| price | Number (integer) | ✓ | 料金 |

---

### 2.4 TimeSlot（予約枠）

**Content-Type Builder** → **Create new collection type** → `time-slot`

| フィールド名 | タイプ | 必須 | 詳細 |
|------------|-------|------|------|
| date | Date | ✓ | 日付 |
| start_time | Time | ✓ | 開始時刻 |
| end_time | Time | ✓ | 終了時刻 |
| staff | Relation | ✓ | Staff (Many to One) |
| is_available | Boolean | ✓ | 利用可能フラグ（デフォルト: true）|

**Relation 設定:**
- TimeSlot (Many) → Staff (One)

**Boolean フィールド設定:**
- Default value: `true`

---

### 2.5 Reservation（予約）

**Content-Type Builder** → **Create new collection type** → `reservation`

| フィールド名 | タイプ | 必須 | 詳細 |
|------------|-------|------|------|
| customer_name | Text | ✓ | 顧客名 |
| customer_email | Email | ✓ | メールアドレス |
| date | Date | ✓ | 予約日 |
| start_time | Time | ✓ | 開始時刻 |
| end_time | Time | ✓ | 終了時刻 |
| staff | Relation | ✓ | Staff (Many to One) |
| menu | Relation | ✓ | Menu (Many to One) |
| status | Enumeration | ✓ | ステータス |

**Relation 設定:**
- Reservation (Many) → Staff (One)
- Reservation (Many) → Menu (One)

**Enumeration 設定 (status):**
- `pending` - 保留中
- `confirmed` - 確定
- `canceled` - キャンセル

**Default value:** `pending`

---

## 3. API トークンの作成

### 3.1 API トークンの生成

1. Strapi 管理画面にログイン
2. **Settings** → **API Tokens** → **Create new API Token**
3. 以下の設定で作成：
   - **Name**: `FastAPI Integration`
   - **Token duration**: `Unlimited`
   - **Token type**: `Full access` または `Custom`

### 3.2 トークンの保存

生成されたトークンをコピーして、FastAPI プロジェクトの `.env` ファイルに設定します：

```env
STRAPI_URL=http://localhost:1337
STRAPI_API_TOKEN=生成されたトークンをここに貼り付け
```

⚠️ **重要**: トークンは一度しか表示されないので、必ず保存してください。

---

## 4. API 権限の設定

### 4.1 Public 権限の設定（オプション）

**Settings** → **Users & Permissions plugin** → **Roles** → **Public**

テスト用に以下の権限を有効化（本番環境では適切に制限してください）：

- **reservation**: `find`, `findOne`, `create`, `update`
- **time-slot**: `find`, `findOne`, `update`
- **staff**: `find`, `findOne`
- **menu**: `find`, `findOne`
- **store**: `find`, `findOne`

### 4.2 Authenticated 権限の設定

**Settings** → **Users & Permissions plugin** → **Roles** → **Authenticated**

必要に応じて権限を設定します。

---

## 5. TimeSlot 自動生成バッチの実装

### 5.1 Bootstrap ファイルの作成

TimeSlot を自動生成するために、Strapi の Cron ジョブを設定します。

**ファイルパス**: `strapi-backend/src/index.js`

```javascript
module.exports = {
  /**
   * An asynchronous register function that runs before
   * your application is initialized.
   */
  register(/* { strapi } */) {},

  /**
   * An asynchronous bootstrap function that runs before
   * your application gets started.
   */
  async bootstrap({ strapi }) {
    // TimeSlot 自動生成 Cron ジョブ
    strapi.cron.add({
      // 毎日午前0時に実行
      generateTimeSlots: {
        task: async ({ strapi }) => {
          console.log('TimeSlot 自動生成バッチを開始します...');

          try {
            // 全スタッフを取得
            const staffs = await strapi.entityService.findMany(
              'api::staff.staff',
              {
                populate: ['store'],
              }
            );

            const now = new Date();
            const daysToGenerate = 7; // 7日分の枠を生成

            for (const staff of staffs) {
              console.log(`スタッフ ${staff.name} の TimeSlot を生成中...`);

              for (let d = 0; d < daysToGenerate; d++) {
                const targetDate = new Date(now);
                targetDate.setDate(targetDate.getDate() + d);

                // 営業時間内で1時間ごとの枠を作成
                for (let hour = 10; hour < 18; hour++) {
                  const startTime = `${hour.toString().padStart(2, '0')}:00:00`;
                  const endTime = `${(hour + 1).toString().padStart(2, '0')}:00:00`;

                  // 既存の TimeSlot をチェック
                  const existing = await strapi.entityService.findMany(
                    'api::time-slot.time-slot',
                    {
                      filters: {
                        staff: staff.id,
                        date: targetDate.toISOString().split('T')[0],
                        start_time: startTime,
                      },
                    }
                  );

                  // 存在しない場合のみ作成
                  if (existing.length === 0) {
                    await strapi.entityService.create(
                      'api::time-slot.time-slot',
                      {
                        data: {
                          date: targetDate.toISOString().split('T')[0],
                          start_time: startTime,
                          end_time: endTime,
                          staff: staff.id,
                          is_available: true,
                        },
                      }
                    );
                  }
                }
              }
            }

            console.log('TimeSlot 自動生成バッチが完了しました');
          } catch (error) {
            console.error('TimeSlot 自動生成エラー:', error);
          }
        },
        options: {
          rule: '0 0 * * *', // 毎日午前0時に実行
          tz: 'Asia/Tokyo',
        },
      },
    });

    console.log('Cron ジョブが登録されました');
  },
};
```

### 5.2 手動でバッチを実行する API の作成（オプション）

開発時に便利な手動実行用のカスタム API を作成します。

**ファイルパス**: `strapi-backend/src/api/time-slot/routes/custom-routes.js`

```javascript
module.exports = {
  routes: [
    {
      method: 'POST',
      path: '/time-slots/generate',
      handler: 'time-slot.generate',
      config: {
        policies: [],
        middlewares: [],
      },
    },
  ],
};
```

**ファイルパス**: `strapi-backend/src/api/time-slot/controllers/time-slot.js`

コントローラーを拡張します：

```javascript
'use strict';

const { createCoreController } = require('@strapi/strapi').factories;

module.exports = createCoreController('api::time-slot.time-slot', ({ strapi }) => ({
  /**
   * TimeSlot を手動生成
   */
  async generate(ctx) {
    try {
      const { days = 7 } = ctx.request.body;

      // 全スタッフを取得
      const staffs = await strapi.entityService.findMany('api::staff.staff', {
        populate: ['store'],
      });

      const now = new Date();
      let createdCount = 0;

      for (const staff of staffs) {
        for (let d = 0; d < days; d++) {
          const targetDate = new Date(now);
          targetDate.setDate(targetDate.getDate() + d);

          for (let hour = 10; hour < 18; hour++) {
            const startTime = `${hour.toString().padStart(2, '0')}:00:00`;
            const endTime = `${(hour + 1).toString().padStart(2, '0')}:00:00`;

            // 既存チェック
            const existing = await strapi.entityService.findMany(
              'api::time-slot.time-slot',
              {
                filters: {
                  staff: staff.id,
                  date: targetDate.toISOString().split('T')[0],
                  start_time: startTime,
                },
              }
            );

            if (existing.length === 0) {
              await strapi.entityService.create('api::time-slot.time-slot', {
                data: {
                  date: targetDate.toISOString().split('T')[0],
                  start_time: startTime,
                  end_time: endTime,
                  staff: staff.id,
                  is_available: true,
                },
              });
              createdCount++;
            }
          }
        }
      }

      ctx.body = {
        success: true,
        message: `${createdCount} 件の TimeSlot を生成しました`,
        createdCount,
      };
    } catch (error) {
      ctx.throw(500, error);
    }
  },
}));
```

---

## 6. 初期データの投入

### 6.1 管理画面からデータを作成

Strapi 管理画面の **Content Manager** から、以下のデータを作成します：

#### Store（店舗）の例

```
Name: 本店
Address: 東京都渋谷区〇〇
Open Time: 10:00:00
Close Time: 18:00:00
```

#### Staff（スタッフ）の例

```
Name: 田中太郎
Store: 本店
Working Days: {"monday": true, "tuesday": true, ...}
```

#### Menu（メニュー）の例

```
Name: カット
Duration Min: 60
Price: 5000
```

### 6.2 TimeSlot の生成

手動生成 API を実行：

```bash
curl -X POST http://localhost:1337/api/time-slots/generate \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"days": 7}'
```

---

## 7. 動作確認

### 7.1 API のテスト

```bash
# Store 一覧を取得
curl http://localhost:1337/api/stores

# Staff 一覧を取得
curl http://localhost:1337/api/staffs

# TimeSlot 一覧を取得
curl http://localhost:1337/api/time-slots
```

### 7.2 FastAPI との連携テスト

1. FastAPI を起動
2. FastAPI のドキュメント（http://localhost:8000/docs）にアクセス
3. 予約作成 API をテスト

---

## トラブルシューティング

### API トークンが無効

- トークンが正しくコピーされているか確認
- トークンの有効期限を確認
- API 権限が適切に設定されているか確認

### TimeSlot が生成されない

- Staff が正しく作成されているか確認
- Cron ジョブのログを確認: `console.log` の出力をチェック
- 手動生成 API で確認

### リレーションエラー

- コンテンツタイプの Relation 設定を再確認
- データ作成時に正しい ID を指定しているか確認

---

## まとめ

これで Strapi の準備は完了です！

✅ コンテンツタイプの作成  
✅ API トークンの設定  
✅ TimeSlot 自動生成バッチの実装  
✅ 初期データの投入

次は FastAPI と連携して予約システムを動かしてみましょう！

