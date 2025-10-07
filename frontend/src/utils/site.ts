import config from '@/configs/config.json'

export function siteUrl(path: string): string {
  const trimPath = path.replace(/^\/|\/$/g, '')
  return `${config.site.baseUrl}/${trimPath}`
}

// https://shop.pal-system.co.jp/itemimage-ipal-palsystem2/itemimg/M_COP09_02_210_2024042.jpg?imwidth=220
export function itemImageUrl(
  imageCode: string,
  sizeType = 'M', // M, S
  size = '220',
  ext = 'jpg',
): string {
  const baseUrl = config.itemImage.url
  const fileName = `${sizeType}_${imageCode}.${ext}`
  return `${baseUrl}/${fileName}?imwidth=${size}`
}

export function getAssetPath(sourcePath: string): string {
  const images: Record<string, { default: string }> = import.meta.glob(
    '/src/assets/img/**/*.{jpg,png,svg}', // ネストされたディレクトリのすべての画像を取得
    { eager: true },
  )
  const relPath = sourcePath.replace(/^\//, '')
  const asset = images[`/src/assets/${relPath}`]
  if (asset) {
    return asset.default
  }

  return ''
}
