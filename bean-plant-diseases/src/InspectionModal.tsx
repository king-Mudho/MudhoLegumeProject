import React from 'react';
import { useTranslation } from 'react-i18next';
import { IonButton, IonModal, IonHeader, IonToolbar, IonTitle } from '@ionic/react';

const InspectionModal = ({ showModal, closeModal, responseData } : any) => {
  const { t } = useTranslation();

  return (
    <IonModal isOpen={showModal} onDidDismiss={closeModal}>
      <IonHeader>
        <IonToolbar>
          <IonTitle>{t('inspectionResults')}</IonTitle>
          <IonButton slot="end" onClick={closeModal}>
            {t('close')}
          </IonButton>
        </IonToolbar>
      </IonHeader>
      <div className="ion-padding p-5 scrollable-content">
        {responseData.disease && (
          <div>
            <h3>{t('diseaseInformation')}</h3>
            <p>{t('name')}: {responseData.disease.name}</p>
            <p>{t('cause')}: {responseData.disease.cause}</p>
            <p>{t('cure')}: {responseData.disease.cure}</p>
            <h4>{t('preventionStrategies')}</h4>
            <ul>
              {responseData.disease.preventions.map((prevention : any) => (
                <li key={prevention.id}>{prevention.description}</li>
              ))}
            </ul>
            <h4>{t('pesticides')}</h4>
            <ul>
              {responseData.disease.pesticides.map((pesticide : any) => (
                <li key={pesticide.id}>{pesticide.description}</li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </IonModal>
  );
};

export default InspectionModal;
