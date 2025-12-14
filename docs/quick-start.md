# クイックスタートガイド

予約管理システムを最速で起動するための手順です。

## 前提条件

- Node.js 18.x 以上
- Python 3.9 以上
- PostgreSQL または SQLite（開発用）

---

## ステップ1: Strapi のセットアップ（10分）

### 1.1 Strapi プロジェクトの作成

```bash
# プロジェクトルートで実行
npx create-strapi-app@latest strapi-backend --quickstart
cd strapi-backend
npm run develop
```

### 1.2 管理者アカウントの作成

ブラウザで `http://localhost:1337/admin` にアクセスし、管理者アカウントを作成します。

### 1.3 コンテンツタイプの作成

**Content-Type Builder** で以下の5つのコンテンツタイプを作成します：

#### 1. Store（店舗）
- name (Text) ✓
- address (Text) ✓
- open_time (Time) ✓
- close_time (Time) ✓

#### 2. Staff（スタッフ）
- name (Text) ✓
- store (Relation: Many to One - Store) ✓
- working_days (JSON)

#### 3. Menu（メニュー）
- name (Text) ✓
- duration_min (Number - integer) ✓
- price (Number - integer) ✓

#### 4. TimeSlot（予約枠）
- date (Date) ✓
- start_time (Time) ✓
- end_time (Time) ✓
- staff (Relation: Many to One - Staff) ✓
- is_available (Boolean - default: true) ✓

#### 5. Reservation（予約）
- customer_name (Text) ✓
- customer_email (Email) ✓
- date (Date) ✓
- start_time (Time) ✓
- end_time (Time) ✓
- staff (Relation: Many to One - Staff) ✓
- menu (Relation: Many to One - Menu) ✓
- status (Enumeration: pending, confirmed, canceled - default: pending) ✓

### 1.4 API トークンの作成

1. **Settings** → **API Tokens** → **Create new API Token**
2. Name: `FastAPI Integration`
3. Token duration: `Unlimited`
4. Token type: `Full access`
5. **生成されたトークンをコピー**（後で使用）

### 1.5 API 権限の設定

**Settings** → **Users & Permissions plugin** → **Roles** → **Public**

以下にチェックを入れる：
- **reservation**: find, findOne, create, update
- **time-slot**: find, findOne, update
- **staff**: find, findOne
- **menu**: find, findOne
- **store**: find, findOne

### 1.6 初期データの作成

**Content Manager** で以下のデータを作成：

#### Store を1件作成
```
Name: テスト店舗
Address: 東京都渋谷区
Open Time: 10:00:00
Close Time: 18:00:00
```

#### Staff を1件作成
```
Name: テストスタッフ
Store: テスト店舗（選択）
Working Days: {} (空のJSONでOK)
```

#### Menu を1件作成
```
Name: カット
Duration Min: 60
Price: 5000
```

---

## ステップ2: TimeSlot 自動生成の設定（5分）

### 2.1 Cron ジョブの設定

Strapi プロジェクトの `src/index.js` を編集：

```bash
cd strapi-backend
```

`src/index.js` を以下の内容に置き換え：

```javascript
module.exports = {
  register(/* { strapi } */) {},

  async bootstrap({ strapi }) {
    // TimeSlot 自動生成
    const generateTimeSlots = async () => {
      console.log('TimeSlot 生成中...');
      
      const staffs = await strapi.entityService.findMany('api::staff.staff');
      const now = new Date();
      
      for (const staff of staffs) {
        for (let d = 0; d < 7; d++) {
          const targetDate = new Date(now);
          targetDate.setDate(targetDate.getDate() + d);
          const dateStr = targetDate.toISOString().split('T')[0];
          
          for (let hour = 10; hour < 18; hour++) {
            const startTime = `${hour.toString().padStart(2, '0')}:00:00`;
            const endTime = `${(hour + 1).toString().padStart(2, '0')}:00:00`;
            
            const existing = await strapi.entityService.findMany(
              'api::time-slot.time-slot',
              {
                filters: {
                  staff: staff.id,
                  date: dateStr,
                  start_time: startTime,
                },
              }
            );
            
            if (existing.length === 0) {
              await strapi.entityService.create('api::time-slot.time-slot', {
                data: {
                  date: dateStr,
                  start_time: startTime,
                  end_time: endTime,
                  staff: staff.id,
                  is_available: true,
                },
              });
            }
          }
        }
      }
      
      console.log('TimeSlot 生成完了');
    };
    
    // 起動時に実行
    await generateTimeSlots();
    
    // 毎日午前0時に実行
    strapi.cron.add({
      generateTimeSlots: {
        task: generateTimeSlots,
        options: {
          rule: '0 0 * * *',
          tz: 'Asia/Tokyo',
        },
      },
    });
  },
};
```

### 2.2 Strapi を再起動

```bash
npm run develop
```

起動時に TimeSlot が自動生成されます。

---

## ステップ3: FastAPI のセットアップ（5分）

### 3.1 環境変数の設定

プロジェクトルートに戻る：

```bash
cd ..
```

`.env` ファイルを作成：

```bash
cp .env.example .env
```

`.env` を編集して API トークンを設定：

```env
STRAPI_URL=http://localhost:1337
STRAPI_API_TOKEN=ステップ1.4でコピーしたトークンを貼り付け
```

### 3.2 Python 仮想環境の作成

```bash
python -m venv venv

# macOS/Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3.3 依存関係のインストール

```bash
pip install -r requirements.txt
```

### 3.4 FastAPI の起動

```bash
uvicorn app.main:app --reload
```

起動後、以下にアクセス：
- API: http://localhost:8000
- ドキュメント: http://localhost:8000/docs

---

## ステップ4: 動作確認（5分）

### 4.1 TimeSlot の確認

ブラウザで確認：
```
http://localhost:1337/api/time-slots
```

7日分の TimeSlot が生成されているはずです。

### 4.2 予約APIのテスト

FastAPI のドキュメント（http://localhost:8000/docs）で以下を実行：

**POST /api/reservations** に以下のデータを送信：

```json
{
  "customer_name": "山田太郎",
  "customer_email": "yamada@example.com",
  "date": "2025-12-15",
  "start_time": "10:00:00",
  "end_time": "11:00:00",
  "staff_id": 1,
  "menu_id": 1
}
```

✅ 成功すれば予約が作成されます！

### 4.3 同時予約防止のテスト

同じ内容でもう一度予約を試してください。

❌ `409 Conflict` エラーが返れば、同時予約防止が動作しています！

---

## トラブルシューティング

### Strapi が起動しない

```bash
# 依存関係を再インストール
cd strapi-backend
rm -rf node_modules package-lock.json
npm install
npm run develop
```

### FastAPI が起動しない

```bash
# 仮想環境を再作成
rm -rf venv
python -m venv venv
source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
```

### TimeSlot が生成されない

1. Strapi でスタッフが作成されているか確認
2. Strapi のコンソールログを確認
3. 手動で Strapi を再起動

### 予約が作成できない

1. `.env` の API トークンが正しいか確認
2. Strapi の API 権限が設定されているか確認
3. TimeSlot が存在するか確認（http://localhost:1337/api/time-slots）
4. staff_id と menu_id が正しいか確認

---

## 次のステップ

✅ システムが動作したら：

1. 複数のスタッフ・メニューを追加
2. 営業時間を調整
3. 予約管理画面の開発（Next.js など）
4. メール通知機能の追加
5. 本番環境へのデプロイ

詳細は各ドキュメントを参照してください：
- [設計ドキュメント](./archtechture.md)
- [Strapi 詳細セットアップ](./strapi-setup.md)

