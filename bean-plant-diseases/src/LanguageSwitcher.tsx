import React from 'react';
import { useTranslation } from 'react-i18next';
import { IonButton } from '@ionic/react';

const LanguageSwitcher = () => {
  const { i18n } = useTranslation();

  const changeLanguage = (lng: string) => {
    i18n.changeLanguage(lng);
  };

  return (
    <div>
      <IonButton onClick={() => changeLanguage('en')}>English</IonButton>
      <IonButton onClick={() => changeLanguage('es')}>Español</IonButton>
    </div>
  );
};

export default LanguageSwitcher;
