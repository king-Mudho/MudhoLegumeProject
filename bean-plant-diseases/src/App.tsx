import React from 'react';
import { IonApp, IonRouterOutlet, setupIonicReact } from '@ionic/react';
import { IonReactRouter } from '@ionic/react-router';
import { Route, Redirect } from 'react-router-dom';

// Page imports
import LoginPage from './pages/LoginPage';
import SignupPage from './pages/SignupPage';
import HomePage from './pages/HomePage';
import AboutPage from './pages/AboutPage';
import MainMenuPage from './pages/MainMenuPage';
import { auth } from './api';

// Internationalization
import './i18n';

// Core CSS required for Ionic components to work properly
import '@ionic/react/css/core.css';

// Basic CSS for apps built with Ionic
import '@ionic/react/css/normalize.css';
import '@ionic/react/css/structure.css';
import '@ionic/react/css/typography.css';

// Optional CSS utils that can be commented out
import '@ionic/react/css/padding.css';
import '@ionic/react/css/float-elements.css';
import '@ionic/react/css/text-alignment.css';
import '@ionic/react/css/text-transformation.css';
import '@ionic/react/css/flex-utils.css';
import '@ionic/react/css/display.css';

// Theme variables
import './theme/variables.css';

// Bootstrap CSS - IMPORTANT: Import after Ionic CSS
import 'bootstrap/dist/css/bootstrap.min.css';

// Initialize Ionic React
setupIonicReact();

const App: React.FC = () => (
  <IonApp>
    <IonReactRouter>
      <IonRouterOutlet>
        {/* Main Routes */}
        <Route
          path="/home"
          render={() => (auth.isLoggedIn() ? <MainMenuPage /> : <Redirect to="/login" />)}
        />
        <Route
          path="/login"
          exact
          render={() => (auth.isLoggedIn() ? <Redirect to="/home" /> : <LoginPage />)}
        />
        <Route path="/signup" component={SignupPage} exact />
        <Route path="/prediction" exact render={() => <Redirect to="/home/predictions" />} />
        <Route path="/about" component={AboutPage} exact />
        <Redirect exact from="/" to="/home" />
      </IonRouterOutlet>
    </IonReactRouter>
  </IonApp>
);

export default App;
