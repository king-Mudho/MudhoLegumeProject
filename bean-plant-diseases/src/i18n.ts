import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import LanguageDetector from 'i18next-browser-languagedetector';

// Import translation files
import en from '../public/locales/en.json';
import sh from '../public/locales/sh.json';
import nd from '../public/locales/nd.json';



i18n
    .use(LanguageDetector)
    .use(initReactI18next)
    .init({
        resources: {
            en: {
                translation: en,
            },
            sh: {
                translation: sh,
            },
            nd: {
                translation: nd,
            },
        },
        fallbackLng: 'en',
        debug: import.meta.env.DEV,
        interpolation: {
            escapeValue: false, // React already escapes by default
        },
    });

export default i18n;
