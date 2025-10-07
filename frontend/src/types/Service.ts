export interface ItemInfo {
  企画回: string
  媒体コード: string
  掲載ページ: string
  売場コード: string
  使用コマ数: string
  配置種別: string
  注文番号: string
  商品コード: string
  商品名: string
  組合員供給価格: string
  使用コマ面積: number
}

export interface CatalogInfo {
  value: string
  label: string
  meta: {
    prefix: string
  }
}
