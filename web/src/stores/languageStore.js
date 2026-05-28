import { ref } from 'vue'
import { defineStore } from 'pinia'

export const useLanguageStore = defineStore('language', () => {
  // 状态
  const currentLanguage = ref('zh-CN')
  const availableLanguages = ref([
    { code: 'zh-CN', name: '简体中文' },
  ])

  // 动作
  function setLanguage(languageCode) {
    currentLanguage.value = languageCode
    localStorage.setItem('language', languageCode)
  }

  function getLanguageName(code) {
    const language = availableLanguages.value.find(lang => lang.code === code)
    return language ? language.name : code
  }

  // 初始化时从localStorage读取语言设置
  const storedLanguage = localStorage.getItem('language')
  if (storedLanguage) {
    currentLanguage.value = storedLanguage
  }

  return {
    currentLanguage,
    availableLanguages,
    setLanguage,
    getLanguageName
  }
}) 