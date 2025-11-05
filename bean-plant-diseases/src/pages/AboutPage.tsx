import React from 'react';
import {
  IonContent,
  IonHeader,
  IonPage,
  IonTitle,
  IonToolbar,
  IonCard,
  IonCardHeader,
  IonCardTitle,
  IonCardContent,
  IonGrid,
  IonRow,
  IonCol,
  IonIcon,
  IonButton
} from '@ionic/react';
import { 
  leaf, 
  analytics, 
  flask, 
  images, 
  settings, 
  hammer, 
  cloud, 
  brush, 
  chatbox,
  informationCircle
} from 'ionicons/icons';
import './AboutPage.css';

const AboutPage: React.FC = () => {
  const features = [
    { 
      icon: leaf, 
      title: "Plant Disease Detection", 
      description: "Identify plant diseases using AI-powered analysis of images of plants.",
      color: "#4d8b31"
    },
    { 
      icon: analytics, 
      title: "Disease Severity Analysis", 
      description: "Analyze the severity of plant diseases to determine appropriate treatment.",
      color: "#ea5c2b"
    },
    { 
      icon: flask, 
      title: "Recommendation System", 
      description: "Receive recommendations for controlling and preventing plant diseases based on AI algorithms.",
      color: "#3f5dab"
    },
    { 
      icon: images, 
      title: "Image Dataset Augmentation", 
      description: "Augment image datasets for training AI models to improve disease detection accuracy.",
      color: "#8b5e83"
    },
    { 
      icon: settings, 
      title: "Custom Model Configuration", 
      description: "Configure custom AI models to suit specific plant species or disease types for enhanced accuracy.",
      color: "#5c946e"
    },
    { 
      icon: hammer, 
      title: "Model Fine-Tuning", 
      description: "Fine-tune AI models to adapt to new plant diseases or environmental conditions for continuous improvement.",
      color: "#d86843"
    },
    { 
      icon: cloud, 
      title: "Cloud Integration", 
      description: "Integrate with cloud services for scalable processing and storage of plant disease data and AI models.",
      color: "#6184d8"
    },
    { 
      icon: brush, 
      title: "User-Friendly Interface", 
      description: "Access the AI application through a user-friendly interface for easy interaction and navigation.",
      color: "#c17817"
    },
  ];

  return (
    <IonPage className="about-page">
      <IonHeader>
        <IonToolbar className="about-toolbar">
          <IonTitle>About Legume Doctor</IonTitle>
        </IonToolbar>
      </IonHeader>
      
      <IonContent className="about-content">
        <div className="about-hero">
          <div className="hero-content">
            <h1>Protecting Crops With Artificial Intelligence</h1>
            <p>Our mission is to empower farmers with cutting-edge technology to identify, treat, and prevent bean plant diseases.</p>
            <IonButton className="learn-more-btn" fill="solid">
              <IonIcon icon={informationCircle} slot="start" />
              Learn More
            </IonButton>
          </div>
        </div>
        
        <div className="features-section">
          <div className="section-header">
            <h2>Key Features</h2>
            <div className="section-divider"></div>
            <p>Discover the powerful capabilities of our bean disease detection system</p>
          </div>
          
          <IonGrid>
            <IonRow>
              {features.map((feature, index) => (
                <IonCol size="12" sizeMd="6" sizeLg="3" key={index}>
                  <IonCard className="feature-card">
                    <div className="card-icon-wrapper" style={{ backgroundColor: feature.color }}>
                      <IonIcon icon={feature.icon} className="feature-icon" />
                    </div>
                    <IonCardHeader>
                      <IonCardTitle>{feature.title}</IonCardTitle>
                    </IonCardHeader>
                    <IonCardContent>
                      {feature.description}
                    </IonCardContent>
                  </IonCard>
                </IonCol>
              ))}
            </IonRow>
          </IonGrid>
        </div>
    
      </IonContent>
    </IonPage>
  );
};

export default AboutPage;