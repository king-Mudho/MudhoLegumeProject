import React from 'react';
import {
  IonContent,
  IonPage,
  IonIcon,
  IonButton,
  IonCard,
  IonCardHeader,
  IonCardContent,
  IonCardTitle,
  IonChip,
  IonLabel
} from '@ionic/react';
import { 
  leafOutline, 
  imageOutline, 
  cloudUploadOutline, 
  checkmarkCircleOutline,
  searchOutline,
  analyticsOutline,
  helpCircleOutline,
  medkitOutline,
  eyeOutline,
  chevronForwardOutline,
  barChartOutline,
  informationCircleOutline,
  shieldOutline
} from 'ionicons/icons';
import { Link } from 'react-router-dom';
import './HomePage.css';

const HomePage = () => {
  return (
    <IonPage className="home-page">
      <IonContent fullscreen className="home-content">
        <div className="fullscreen-container">
          {/* Hero Section */}
          <div className="hero-section">
            <div className="section-header centered">
            </div>

            <div className="stats-container">
              <div className="stat-card">
                <div className="stat-value">95%</div>
                <div className="stat-label">Detection Accuracy</div>
              </div>
              <div className="stat-card">
                <div className="stat-value">60%</div>
                <div className="stat-label">Yield Improvement</div>
              </div>
              <div className="stat-card">
                <div className="stat-value">5k+</div>
                <div className="stat-label">Farmers Helped</div>
              </div>
              <div className="stat-card">
                <div className="stat-value">12</div>
                <div className="stat-label">Disease Types</div>
              </div>
            </div>
          </div>

          {/* How It Works Section */}
          <div className="process-section">
            <div className="section-header">
              <h2 className="section-title">How It Works</h2>
              <p className="section-subtitle">Identify and treat bean diseases in three simple steps</p>
            </div>
            
            <div className="process-steps">
              <div className="process-step">
                <div className="step-icon">
                  <IonIcon icon={imageOutline} />
                  <div className="step-number">1</div>
                </div>
                <h3 className="step-title">Take Photos</h3>
                <p className="step-description">
                  Capture clear images of your bean plants showing any concerning areas or symptoms
                </p>
              </div>
              
              <div className="process-step">
                <div className="step-icon">
                  <IonIcon icon={cloudUploadOutline} />
                  <div className="step-number">2</div>
                </div>
                <h3 className="step-title">Upload Images</h3>
                <p className="step-description">
                  Submit your photos through our easy-to-use app interface
                </p>
              </div>
              
              <div className="process-step">
                <div className="step-icon">
                  <IonIcon icon={checkmarkCircleOutline} />
                  <div className="step-number">3</div>
                </div>
                <h3 className="step-title">Get Results</h3>
                <p className="step-description">
                  Receive detailed analysis and actionable treatment recommendations
                </p>
              </div>
            </div>
            
            <div className="center-button">
              <Link to="/home/predictions">
                <IonButton className="process-button" shape="round">
                  Try It Now
                  <IonIcon icon={chevronForwardOutline} slot="end" />
                </IonButton>
              </Link>
            </div>
          </div>

          {/* Features Section */}
          <div className="features-section">
            <div className="section-header">
              <h2 className="section-title">Key Features</h2>
              <p className="section-subtitle">Advanced tools to keep your crops healthy</p>
            </div>
            
            <div className="feature-cards">
              <IonCard className="feature-card">
                <div className="feature-icon-wrapper">
                  <IonIcon icon={searchOutline} />
                </div>
                <IonCardHeader>
                  <IonCardTitle>Disease Detection</IonCardTitle>
                </IonCardHeader>
                <IonCardContent>
                  Identify common bean diseases with 95% accuracy using our advanced image recognition technology
                </IonCardContent>
              </IonCard>
              
              <IonCard className="feature-card">
                <div className="feature-icon-wrapper accent">
                  <IonIcon icon={analyticsOutline} />
                </div>
                <IonCardHeader>
                  <IonCardTitle>Severity Analysis</IonCardTitle>
                </IonCardHeader>
                <IonCardContent>
                  Understand the progression of disease with detailed severity assessments and impact predictions
                </IonCardContent>
              </IonCard>
              
              <IonCard className="feature-card">
                <div className="feature-icon-wrapper success">
                  <IonIcon icon={medkitOutline} />
                </div>
                <IonCardHeader>
                  <IonCardTitle>Treatment Plans</IonCardTitle>
                </IonCardHeader>
                <IonCardContent>
                  Receive customized treatment recommendations based on the specific disease and severity
                </IonCardContent>
              </IonCard>
              
              <IonCard className="feature-card">
                <div className="feature-icon-wrapper warning">
                  <IonIcon icon={shieldOutline} />
                </div>
                <IonCardHeader>
                  <IonCardTitle>Prevention Strategies</IonCardTitle>
                </IonCardHeader>
                <IonCardContent>
                  Learn effective prevention methods to protect your crops from future disease outbreaks
                </IonCardContent>
              </IonCard>
            </div>
          </div>

          {/* CTA Section */}
          <div className="cta-section">
            <h2 className="cta-title">Ready to protect your bean crops?</h2>
            <p className="cta-description">Join thousands of farmers who are already using our AI-powered disease detection</p>
            <Link to="/home/predictions">
              <IonButton className="cta-button large" shape="round" size="large">
                Start Your First Scan
                <IonIcon icon={chevronForwardOutline} slot="end" />
              </IonButton>
            </Link>
          </div>
        </div>
      </IonContent>
    </IonPage>
  );
};

export default HomePage;