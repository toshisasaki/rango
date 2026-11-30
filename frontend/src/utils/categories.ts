export const GROCERY_CATEGORIES = [
  { value: 'Produce', key: 'produce' },
  { value: 'Dairy & Chilled', key: 'dairy' },
  { value: 'Meat & Seafood', key: 'meat' },
  { value: 'Bakery', key: 'bakery' },
  { value: 'Dry Goods & Pantry', key: 'pantry' },
  { value: 'Frozen', key: 'frozen' },
  { value: 'Household & Hygiene', key: 'household' },
  { value: 'Other', key: 'other' },
] as const

const CATEGORY_ALIAS_MAP: Record<string, string> = {
  produce: 'produce',
  hortifruti: 'produce',
  'hortifrúti': 'produce',
  'dairy & chilled': 'dairy',
  dairy: 'dairy',
  'laticínios': 'dairy',
  'laticínios e refrigerados': 'dairy',
  'meat & seafood': 'meat',
  meat: 'meat',
  carnes: 'meat',
  'carnes e peixes': 'meat',
  bakery: 'bakery',
  padaria: 'bakery',
  'dry goods & pantry': 'pantry',
  'dry goods': 'pantry',
  pantry: 'pantry',
  mercearia: 'pantry',
  'mercearia e despensa': 'pantry',
  frozen: 'frozen',
  congelados: 'frozen',
  'household & hygiene': 'household',
  household: 'household',
  'higiene e limpeza': 'household',
  other: 'other',
  outros: 'other',
  general: 'other',
}

export function getCategoryLabel(
  category: string | null | undefined,
  t: (key: string) => string,
): string {
  const raw = (category || '').trim()
  if (!raw) return t('grocery.categories.other')
  const mappedKey = CATEGORY_ALIAS_MAP[raw.toLowerCase()]
  if (mappedKey) {
    return t(`grocery.categories.${mappedKey}`)
  }
  return raw
}
