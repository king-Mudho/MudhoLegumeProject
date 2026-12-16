import React, { useState, useRef } from 'react';
import {
  IonAlert,
  IonButton,
  IonCard,
  IonCardHeader,
  IonCardTitle,
  IonCol,
  IonContent,
  IonGrid,
  IonHeader,
  IonIcon,
  IonImg,
  IonInput,
  IonLabel,
  IonLoading,
  IonModal,
  IonPage,
  IonRow,
  IonSkeletonText,
  IonTitle,
  IonToolbar,
  IonChip,
  IonBadge,
  IonItem,
  IonActionSheet
} from '@ionic/react';
import { 
  cloudUpload, 
  eye, 
  imageOutline, 
  closeCircleOutline, 
  checkmarkCircleOutline,
  alertCircleOutline,
  informationCircleOutline,
  leafOutline,
  medkitOutline,
  shieldOutline,
  camera,
  image,
  chevronDown
} from 'ionicons/icons';
import ProgressBarWithText from './ProgressBarWithText';
import './PredictionPage.css';
import { api, errorMessage } from '../api';

const PredictionPage = () => {
  const [selectedFile, setSelectedFile] = useState<any>(null);
  const [imagePreview, setImagePreview] = useState<any>(null);
  const [responseData, setResponseData] = useState<any>({ p: '', s: 0 });
  const [showLoading, setShowLoading] = useState<boolean>(false);
  const [showAlert, setShowAlert] = useState<boolean>(false);
  const [showModal, setShowModal] = useState<boolean>(false);
  const [isDragging, setIsDragging] = useState<boolean>(false);
  const [showActionSheet, setShowActionSheet] = useState<boolean>(false);
  const [alertMessage, setAlertMessage] = useState<string>('');
  
  const fileInputRef = useRef<HTMLInputElement>(null);
  const cameraInputRef = useRef<HTMLInputElement>(null);

  const handleShowAlert = () => {
    setShowAlert(true);
  };

  const handleConfirm = () => {
    setShowAlert(false);
  };

  const handleCancel = () => {
    setShowAlert(false);
  };

  const handleFileInputChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    setResponseData({ p: '', s: 0 });
    const file = event.target.files?.[0];
    if (file) processFile(file);
    // Allow selecting the same file again.
    event.target.value = '';
  };

  const processFile = (file: File) => {
    if (file && file.type.startsWith('image/')) {
      setSelectedFile(file);
      const reader = new FileReader();
      reader.onloadend = () => {
        setImagePreview(reader.result);
      };
      reader.readAsDataURL(file);
    } else {
      setSelectedFile(null);
      setImagePreview(null);
    }
  };

  const handleDragOver = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setIsDragging(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      const file = e.dataTransfer.files[0];
      processFile(file);
    }
  };

  const handleImageOptionClick = () => {
    setShowActionSheet(true);
  };

  const handleCameraClick = () => {
    setShowActionSheet(false);
    if (cameraInputRef.current) {
      cameraInputRef.current.click();
    }
  };

  const handleGalleryClick = () => {
    setShowActionSheet(false);
    if (fileInputRef.current) {
      fileInputRef.current.click();
    }
  };

  const handleSubmit = async (event: React.MouseEvent) => {
    event.preventDefault();
    if (!selectedFile) return;

    setShowLoading(true);
    try {
      const formData = new FormData();
      formData.append('image', selectedFile);
      // Let the browser set the multipart boundary.
      const response = await api.post('/upload/image/', formData);
      setResponseData(response.data);
      setShowModal(true);
    } catch (error) {
      setAlertMessage(
        errorMessage(error, 'Please try again with a different image or check your connection.'),
      );
      handleShowAlert();
    } finally {
      setShowLoading(false);
    }
  };

  const isUncertain = responseData.diagnosis && !responseData.diagnosis.is_confident;
  const isHealthy = responseData.diagnosis?.label === 'healthy';

  const closeModal = () => {
    setShowModal(false);
  };

  const resetForm = () => {
    setSelectedFile(null);
    setImagePreview(null);
    setResponseData({ p: '', s: 0 });
  };

  return (
    <IonPage className="prediction-page">
      <IonHeader>
        <IonToolbar className="prediction-toolbar">
          <IonTitle>Bean Disease Detection</IonTitle>
        </IonToolbar>
      </IonHeader>
      <IonContent className="prediction-content">
        <div className="page-container">
          <div className="upload-section">
            <div className="section-header">
              <h2 className="title">Upload Plant Image</h2>
              <p className="subtitle">Take a clear photo of your bean plant to analyze for diseases</p>
            </div>
            
            <div 
              className={`upload-area ${isDragging ? 'dragging' : ''} ${imagePreview ? 'has-image' : ''}`}
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={handleDrop}
            >
              {!imagePreview ? (
                <>
                  <div className="upload-placeholder">
                    <IonIcon icon={imageOutline} className="upload-icon" />
                    <h3>Add an image of your plant</h3>
                    <p>Drag and drop here or</p>
                    
                    <div className="upload-buttons">
                      <IonButton 
                        fill="solid" 
                        className="camera-button"
                        onClick={handleImageOptionClick}
                      >
                        <IonIcon icon={camera} slot="start" />
                        Take Photo or Choose Image
                        <IonIcon icon={chevronDown} slot="end" />
                      </IonButton>
                    </div>
                    
                    {/* Hidden file inputs */}
                    <input 
                      ref={fileInputRef}
                      type="file" 
                      accept="image/*" 
                      onChange={handleFileInputChange} 
                      style={{ display: 'none' }}
                    />
                    <input 
                      ref={cameraInputRef}
                      type="file" 
                      accept="image/*" 
                      capture="environment"
                      onChange={handleFileInputChange} 
                      style={{ display: 'none' }}
                    />
                  </div>
                </>
              ) : (
                <div className="preview-container">
                  <div className="image-preview-wrapper">
                    <img src={imagePreview} alt="Preview" className="image-preview" />
                    <button className="remove-image-btn" onClick={resetForm}>
                      <IonIcon icon={closeCircleOutline} />
                    </button>
                  </div>
                  
                  {responseData.p && (
                    <div className="prediction-result">
                      <h3 className="result-title">{isUncertain ? `Possibly ${responseData.p}` : responseData.p}</h3>
                      {isUncertain && (
                        <p className="subtitle">
                          The model is not confident. Retake a sharper, well-lit photo of a single leaf,
                          or consult an agronomist.
                        </p>
                      )}
                      {isHealthy && !isUncertain && (
                        <p className="subtitle">No disease detected. Keep monitoring your crop regularly.</p>
                      )}
                      <div className="progress-container">
                        <ProgressBarWithText progress={responseData.s} />
                        <span className="confidence-label">Confidence Level</span>
                      </div>
                    </div>
                  )}
                  
                  <div className="action-buttons">
                    <IonButton 
                      expand="block" 
                      className="submit-button" 
                      onClick={handleSubmit} 
                      disabled={!selectedFile}
                    >
                      <IonIcon icon={cloudUpload} slot="start" />
                      Analyze Image
                    </IonButton>
                    
                    {responseData.p && (
                      <IonButton 
                        expand="block" 
                        className="view-details-button" 
                        onClick={() => setShowModal(true)}
                      >
                        <IonIcon icon={eye} slot="start" />
                        View Details
                      </IonButton>
                    )}
                    
                    <IonButton 
                      expand="block" 
                      fill="outline" 
                      className="retake-button" 
                      onClick={handleImageOptionClick}
                    >
                      <IonIcon icon={camera} slot="start" />
                      Take Another Photo
                    </IonButton>
                  </div>
                </div>
              )}
            </div>
            
            <div className="help-section">
              <h4>For best results:</h4>
              <ul className="tips-list">
                <li>Use clear, well-lit images</li>
                <li>Focus on affected areas of the plant</li>
                <li>Include leaves, stems, and pods if possible</li>
                <li>Avoid shadows and glare</li>
                <li>Hold the camera steady when taking photos</li>
              </ul>
            </div>
          </div>
        </div>

        <IonLoading 
          isOpen={showLoading} 
          message={'Analyzing your plant image...'} 
          spinner="crescent"
        />
        
        <IonAlert
          isOpen={showAlert}
          onDidDismiss={() => setShowAlert(false)}
          header={'Analysis Error'}
          subHeader={'Unable to process your image'}
          message={alertMessage}
          buttons={[
            {
              text: 'Try Again',
              role: 'cancel',
              handler: handleCancel,
            }
          ]}
        />

        <IonActionSheet
          isOpen={showActionSheet}
          onDidDismiss={() => setShowActionSheet(false)}
          header="Select Image Source"
          buttons={[
            {
              text: 'Take Photo',
              icon: camera,
              handler: handleCameraClick,
            },
            {
              text: 'Choose from Gallery',
              icon: image,
              handler: handleGalleryClick,
            },
            {
              text: 'Cancel',
              role: 'cancel',
              handler: () => setShowActionSheet(false),
            },
          ]}
        />

        <IonModal
          isOpen={showModal}
          onDidDismiss={closeModal}
          className="results-modal"
        >
          <IonHeader>
            <IonToolbar className="modal-toolbar">
              <IonTitle>Detailed Analysis Results</IonTitle>
              <IonButton slot="end" onClick={closeModal} fill="clear">
                <IonIcon icon={closeCircleOutline} />
              </IonButton>
            </IonToolbar>
          </IonHeader>
          
          <IonContent className="modal-content">
            {responseData.disease ? (
              <div className="results-container">
                <div className="result-header">
                  <img src={imagePreview} alt="Analyzed Plant" className="result-image" />
                  <div className="disease-summary">
                    {isUncertain && <IonBadge color="warning">Low confidence</IonBadge>}
                    <h2 className="disease-name">{responseData.disease.name}</h2>
                    <IonChip className="confidence-chip">
                      <IonLabel>Confidence: {Math.round(responseData.s * 100)}%</IonLabel>
                    </IonChip>
                  </div>
                </div>
                
                <div className="details-section">
                  <IonItem lines="none" className="detail-item">
                    <IonIcon icon={informationCircleOutline} slot="start" className="detail-icon cause-icon" />
                    <IonLabel>
                      <h3>Cause</h3>
                      <p>{responseData.disease.cause}</p>
                    </IonLabel>
                  </IonItem>
                  
                  <IonItem lines="none" className="detail-item">
                    <IonIcon icon={medkitOutline} slot="start" className="detail-icon cure-icon" />
                    <IonLabel>
                      <h3>Treatment</h3>
                      <p>{responseData.disease.cure}</p>
                    </IonLabel>
                  </IonItem>
                  
                  <div className="prevention-section">
                    <div className="section-header">
                      <IonIcon icon={shieldOutline} className="section-icon" />
                      <h3>Prevention Strategies</h3>
                    </div>
                    <ul className="prevention-list">
                      {responseData.disease.preventions.map((prevention: any) => (
                        <li key={prevention.id} className="prevention-item">
                          <span className="bullet-point">•</span>
                          {prevention.description}
                        </li>
                      ))}
                    </ul>
                  </div>
                  
                  <div className="pesticides-section">
                    <div className="section-header">
                      <IonIcon icon={leafOutline} className="section-icon" />
                      <h3>Recommended Pesticides</h3>
                    </div>
                    <div className="pesticides-list">
                      {responseData.disease.pesticides.map((pesticide: any) => (
                        <IonChip key={pesticide.id} className="pesticide-chip">
                          <IonLabel>{pesticide.description}</IonLabel>
                        </IonChip>
                      ))}
                    </div>
                  </div>
                </div>
               
              </div>
            ) : (
              <div className="empty-state">
                <IonIcon icon={isHealthy ? checkmarkCircleOutline : alertCircleOutline} className="empty-icon" />
                <h3>{isHealthy ? 'Your plant looks healthy' : 'No detailed information available'}</h3>
                <p>
                  {isHealthy
                    ? `Confidence: ${Math.round(responseData.s * 100)}%. Keep monitoring for early signs of disease.`
                    : 'Please complete the analysis first.'}
                </p>
              </div>
            )}
            <p className="ion-padding" style={{ fontSize: '0.8rem', opacity: 0.7 }}>
              This is an AI-assisted estimate, not a laboratory diagnosis. Always follow pesticide label
              instructions and local regulations, and confirm with an agricultural extension officer.
            </p>
          </IonContent>
        </IonModal>
      </IonContent>
    </IonPage>
  );
};

export default PredictionPage;