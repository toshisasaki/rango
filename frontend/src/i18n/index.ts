import { createI18n } from 'vue-i18n'
import ptBR from './pt-BR'
import en from './en'

const savedLocale = localStorage.getItem('rango_locale') || 'pt-BR'

export const i18n = createI18n({
  legacy: false,
  locale: savedLocale,
  fallbackLocale: 'en',
  messages: {
    'pt-BR': ptBR,
    en,
  },
})
