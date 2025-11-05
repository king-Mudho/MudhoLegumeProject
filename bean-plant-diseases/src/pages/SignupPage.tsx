import React, { useState } from 'react';
import { IonContent, IonPage, IonButton, IonInput, IonItem, IonLabel, IonToast, IonIcon, IonSpinner } from '@ionic/react';
import { personOutline, mailOutline, lockClosedOutline, checkmarkOutline } from 'ionicons/icons';
import axios from 'axios';
import './SignupPage.css';
import { BASE_API } from '../api';

const SignupPage: React.FC = () => {
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirm_password, setConfirmPassword] = useState('');
  const [showToast, setShowToast] = useState(false);
  const [toastMessage, setToastMessage] = useState('');
  const [toastColor, setToastColor] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSignup = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    if (password !== confirm_password) {
      setToastMessage('Passwords do not match!');
      setToastColor('danger');
      setShowToast(true);
      return;
    }

    setIsLoading(true);
    try {
      const response = await axios.post(`${BASE_API}/api/register/`, {
        username,
        email,
        password,
        confirm_password,
      });

      console.log('Signup successful:', response.data);
      if (response.data.message) {
        setToastMessage(response.data.message);
      } else {
        setToastMessage('Signup successful! Please log in.');
      }
      setToastColor('success');
      setShowToast(true);
      
      // Redirect to login after successful signup with a short delay
      setTimeout(() => {
        window.location.href = '/login/';
      }, 1500);
      
    } catch (error: any) {
      console.error('Error during signup:', error);
      if (error.response && error.response.data && error.response.data.message) {
        setToastMessage(error.response.data.message);
      } else {
        setToastMessage('Error during signup. Please try again.');
      }
      setToastColor('danger');
      setShowToast(true);
      setIsLoading(false);
    } finally {
      // Only set loading to false if there was an error
      // For success case, we keep loading true during redirect
      if (toastColor === 'danger') {
        setIsLoading(false);
      }
    }
  };

  return (
    <IonPage>
      <div className="signup-page-wrapper">
        <div className="signup-overlay">
          <div className="container">
            <div className="row justify-content-center">
              <div className="col-md-8 col-lg-6">
                <div className="signup-card">
                  <div className="text-center mb-4">
                    <img src="/assets/img/logo.png" alt="App Logo" className="signup-logo" />
                    <h2 className="signup-title">Create Account</h2>
                    <p className="signup-subtitle">Join us to identify and manage bean plant diseases</p>
                  </div>
                  
                  <form onSubmit={handleSignup}>
                    <div className="form-group mb-3">
                      <div className="input-group">
                        <span className="input-group-text">
                          <IonIcon icon={personOutline} />
                        </span>
                        <input
                          type="text"
                          className="form-control"
                          placeholder="Username"
                          value={username}
                          onChange={e => setUsername(e.target.value)}
                          required
                          disabled={isLoading}
                        />
                      </div>
                    </div>
                    
                    <div className="form-group mb-3">
                      <div className="input-group">
                        <span className="input-group-text">
                          <IonIcon icon={mailOutline} />
                        </span>
                        <input
                          type="email"
                          className="form-control"
                          placeholder="Email"
                          value={email}
                          onChange={e => setEmail(e.target.value)}
                          required
                          disabled={isLoading}
                        />
                      </div>
                    </div>
                    
                    <div className="form-group mb-3">
                      <div className="input-group">
                        <span className="input-group-text">
                          <IonIcon icon={lockClosedOutline} />
                        </span>
                        <input
                          type="password"
                          className="form-control"
                          placeholder="Password"
                          value={password}
                          onChange={e => setPassword(e.target.value)}
                          required
                          disabled={isLoading}
                        />
                      </div>
                    </div>
                    
                    <div className="form-group mb-4">
                      <div className="input-group">
                        <span className="input-group-text">
                          <IonIcon icon={checkmarkOutline} />
                        </span>
                        <input
                          type="password"
                          className="form-control"
                          placeholder="Confirm Password"
                          value={confirm_password}
                          onChange={e => setConfirmPassword(e.target.value)}
                          required
                          disabled={isLoading}
                        />
                      </div>
                    </div>
                    
                    <button 
                      type="submit" 
                      className="btn btn-primary btn-signup w-100 mb-3"
                      disabled={isLoading}
                    >
                      {isLoading ? (
                        <>
                          <IonSpinner name="crescent" style={{ marginRight: '8px' }} />
                          Creating Account...
                        </>
                      ) : (
                        'Create Account'
                      )}
                    </button>
                    
                    <div className="text-center mt-4">
                      <p className="login-link">
                        Already have an account? <a href="/login/">Sign In</a>
                      </p>
                    </div>
                  </form>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <IonToast
        isOpen={showToast}
        onDidDismiss={() => setShowToast(false)}
        message={toastMessage}
        duration={3000}
        color={toastColor}
        cssClass="toast-message"
      />
    </IonPage>
  );
};

export default SignupPage;