import React, { useState } from 'react';
import {
  IonContent,
  IonPage,
  IonToast,
  IonIcon,
  IonHeader,
  IonToolbar,
  IonTitle,
  IonSpinner
} from '@ionic/react';
import { mailOutline, lockClosedOutline, logoGoogle, logoFacebook } from 'ionicons/icons';
import axios from 'axios';
import './LoginPage.css';
import { useHistory } from 'react-router';
import { useTranslation } from 'react-i18next';
import { BASE_API } from '../api';

const LoginPage: React.FC = () => {
  const { t } = useTranslation();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [showToast, setShowToast] = useState(false);
  const [errorMessage, setErrorMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const history = useHistory();

  // Debug output to verify the component is rendering
  console.log('LoginPage rendering');

  const handleLogin = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setIsLoading(true);
    try {
      console.log('Attempting login with:', { username, BASE_API });
      const response = await axios.post(`${BASE_API}/api/token/`, {
        username,
        password,
      });
      
      const token = response.data.access;
      localStorage.setItem('token', token);
      console.log('Login successful, token:', token);
      history.push('/home');
    } catch (error) {
      console.error('Login failed:', error);
      setErrorMessage(t('loginFailed') || 'Login failed. Please check your credentials.');
      setShowToast(true);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <IonPage>
      
      <IonContent className="ion-padding">
        {/* Fixed height container with flex centering */}
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100%' }}>
          <div className="card" style={{ width: '100%', maxWidth: '400px', padding: '20px', borderRadius: '10px', boxShadow: '0 4px 12px rgba(0, 0, 0, 0.1)' }}>
            {/* Logo and Welcome Text */}
            <div className="text-center mb-4">
              {/* If logo image doesn't exist, this will gracefully fail */}
              <img src="/assets/img/logo.png" alt="App Logo" className="img-fluid mb-3" style={{ maxWidth: '120px' }} 
                   onError={(e) => { (e.target as HTMLImageElement).style.display = 'none' }} />
              <h2 className="fw-bold">{t('welcomeBack') || 'Welcome Back'}</h2>
              <p className="text-muted">{t('signInToContinue') || 'Please sign in to continue'}</p>
            </div>
            
            {/* Login Form */}
            <form onSubmit={handleLogin}>
              <div className="mb-3">
                <div className="input-group">
                  <span className="input-group-text bg-light">
                    <IonIcon icon={mailOutline} />
                  </span>
                  <input
                    type="text"
                    className="form-control"
                    placeholder={t('username') || 'Username'}
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    required
                    disabled={isLoading}
                  />
                </div>
              </div>
              
              <div className="mb-4">
                <div className="input-group">
                  <span className="input-group-text bg-light">
                    <IonIcon icon={lockClosedOutline} />
                  </span>
                  <input
                    type="password"
                    className="form-control"
                    placeholder={t('password') || 'Password'}
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    required
                    disabled={isLoading}
                  />
                </div>
              </div>
              
              <button 
                type="submit" 
                className="btn btn-primary w-100 py-2 mb-3"
                disabled={isLoading}
              >
                {isLoading ? (
                  <>
                    <IonSpinner name="crescent" style={{ marginRight: '8px' }} />
                    {t('loggingIn') || 'Logging in...'}
                  </>
                ) : (
                  t('login') || 'Login'
                )}
              </button>
              
              <div className="text-center mt-3">
                <p>{t('dontHaveAccount') || "Don't have an account?"} 
                  <a href="/signup" className="ms-1">{t('signUp') || 'Sign up'}</a>
                </p>
              </div>
            </form>
          </div>
        </div>
      </IonContent>
      
      <IonToast
        isOpen={showToast}
        onDidDismiss={() => setShowToast(false)}
        message={errorMessage}
        duration={2000}
        color="danger"
      />
    </IonPage>
  );
};

export default LoginPage;