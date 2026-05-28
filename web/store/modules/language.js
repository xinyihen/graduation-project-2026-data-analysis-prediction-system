import { defineStore } from 'pinia'

export const useLanguageStore = defineStore('language', {
  state: () => ({
    currentLanguage: 'zh-CN',
    availableLanguages: [
      { code: 'zh-CN', name: '简体中文' },
    ]
  }),

  getters: {
    getLanguageName: (state) => (code) => {
      const language = state.availableLanguages.find(lang => lang.code === code)
      return language ? language.name : code
    }
  },

  actions: {
    setLanguage(languageCode) {
      this.currentLanguage = languageCode
      localStorage.setItem('language', languageCode)
    },

    initLanguage() {
      const storedLanguage = localStorage.getItem('language')
      if (storedLanguage) {
        this.currentLanguage = storedLanguage
      }
    }
  }
}) 