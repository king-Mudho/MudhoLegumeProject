import React, { useState, useEffect } from "react";
import {
  BrowserRouter as Router,
  Switch,
  Route,
  Link,
  Redirect,
} from "react-router-dom";
import {
  Button,
  Offcanvas,
  Nav,
  Modal,
  Navbar,
  Container,
} from "react-bootstrap";
import { HiMenu } from "react-icons/hi";
import {
  FaHome,
  FaInfoCircle,
  FaLightbulb,
  FaUserShield,
  FaSignOutAlt,
  FaLeaf,
  FaBell,
  FaUser,
} from "react-icons/fa";
import logo from "./../img/hero.png";
import HomePage from "./HomePage";
import PredictionPage from "./PredictionPage";
import AboutPage from "./AboutPage";
import backgroundImage from "/assets/img/bg.png";
import { api, auth, BASE_API, logout, Me } from "../api";
import "./MainMenuPage.css"; // We'll create this CSS file

const MainMenuPage = () => {
  const [showSidebar, setShowSidebar] = useState(false);
  const [showModal, setShowModal] = useState(false);
  const [username, setUsername] = useState("User");
  const [expanded, setExpanded] = useState(false);
  const [isStaff, setIsStaff] = useState(false);

  useEffect(() => {
    const storedUsername = auth.getUsername();
    if (storedUsername) setUsername(storedUsername);
    // Confirms the session is still valid (401 -> refresh or redirect to login).
    api
      .get<Me>("/me/")
      .then(({ data }) => {
        setUsername(data.username);
        setIsStaff(data.is_staff);
      })
      .catch(() => undefined);
  }, []);

  const handleCloseSidebar = () => setShowSidebar(false);
  const handleShowSidebar = () => setShowSidebar(true);
  const handleCloseModal = () => setShowModal(false);
  const handleShowModal = () => setShowModal(true);

  const handleLogout = async () => {
    await logout();
    window.location.assign("/login");
  };

  return (
    <div className="main-menu-wrapper">
      <Router>
        {/* Top Navbar */}
        <Navbar
          expand="lg"
          className="top-navbar"
          expanded={expanded}
          fixed="top"
        >
          <Container fluid>
            <Button
              variant="link"
              className="sidebar-toggle"
              onClick={handleShowSidebar}
            >
              <HiMenu size={24} />
            </Button>

            <Navbar.Brand className="brand">
              <img
                src={logo}
                height="35"
                className="d-inline-block align-top brand-logo"
                alt="Legume Doctor Logo"
              />
              <span className="brand-text">Legume Doctor</span>
            </Navbar.Brand>

            <Navbar expand="lg" expanded={expanded}>
              <Navbar.Toggle
                aria-controls="navbar-nav"
                onClick={() => setExpanded(!expanded)} // Toggle between true/false
              />
              <Navbar.Collapse id="navbar-nav">
                {/* Navigation items */}
              </Navbar.Collapse>
            </Navbar>

            <Navbar.Collapse id="navbar-nav" className="justify-content-end">
              <Nav className="ms-auto align-items-center">
                <Nav.Link
                  as={Link}
                  to="/home/"
                  className="nav-link-item"
                  onClick={() => setExpanded(false)}
                >
                  <FaHome /> <span className="nav-text">Home</span>
                </Nav.Link>
                <Nav.Link
                  as={Link}
                  to="/home/predictions"
                  className="nav-link-item"
                  onClick={() => setExpanded(false)}
                >
                  <FaLightbulb /> <span className="nav-text">Predictions</span>
                </Nav.Link>
                <Nav.Link
                  as={Link}
                  to="/home/about"
                  className="nav-link-item"
                  onClick={() => setExpanded(false)}
                >
                  <FaInfoCircle /> <span className="nav-text">About</span>
                </Nav.Link>
                <div className="vertical-divider d-none d-lg-block"></div>
                <Nav.Link className="profile-link">
                  <div className="profile-avatar">
                    <FaUser />
                  </div>
                  <span className="profile-name">{username}</span>
                </Nav.Link>
                <Nav.Link className="logout-link" onClick={handleShowModal}>
                  <FaSignOutAlt />
                </Nav.Link>
              </Nav>
            </Navbar.Collapse>
          </Container>
        </Navbar>

        {/* Sidebar */}
        <Offcanvas
          show={showSidebar}
          onHide={handleCloseSidebar}
          placement="start"
          className="main-sidebar"
          backdrop={true}
        >
          <Offcanvas.Header closeButton>
            <Offcanvas.Title className="sidebar-header">
              <img
                src={logo}
                height="40"
                className="sidebar-logo"
                alt="Legume Doctor Logo"
              />
              <span className="sidebar-title">Legume Doctor</span>
            </Offcanvas.Title>
          </Offcanvas.Header>

          <div className="user-profile">
            <div className="user-avatar">
              <FaUser size={24} />
            </div>
            <div className="user-info">
              <h5>{username}</h5>
              <p>Plant Enthusiast</p>
            </div>
          </div>

          <Offcanvas.Body className="sidebar-body">
            <Nav className="sidebar-nav flex-column">
              <Nav.Item>
                <Nav.Link
                  as={Link}
                  to="/home/"
                  className="sidebar-link"
                  onClick={handleCloseSidebar}
                >
                  <FaHome className="sidebar-icon" />
                  <span>Dashboard</span>
                </Nav.Link>
              </Nav.Item>

              <Nav.Item>
                <Nav.Link
                  as={Link}
                  to="/home/predictions"
                  className="sidebar-link"
                  onClick={handleCloseSidebar}
                >
                  <FaLightbulb className="sidebar-icon" />
                  <span>Disease Predictions</span>
                </Nav.Link>
              </Nav.Item>

              <Nav.Item>
                <Nav.Link
                  as={Link}
                  to="/home/about"
                  className="sidebar-link"
                  onClick={handleCloseSidebar}
                >
                  <FaInfoCircle className="sidebar-icon" />
                  <span>About The Project</span>
                </Nav.Link>
              </Nav.Item>

              <div className="sidebar-divider"></div>

              {isStaff && (
              <Nav.Item>
                <Nav.Link
                  href={`${BASE_API}/admin/`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="sidebar-link"
                >
                  <FaUserShield className="sidebar-icon" />
                  <span>Admin Portal</span>
                </Nav.Link>
              </Nav.Item>
              )}

              <Nav.Item>
                <Nav.Link
                  onClick={handleShowModal}
                  className="sidebar-link sidebar-link-logout"
                >
                  <FaSignOutAlt className="sidebar-icon" />
                  <span>Logout</span>
                </Nav.Link>
              </Nav.Item>
            </Nav>

            <div className="sidebar-footer">
              <p>Legume Doctor &copy; {new Date().getFullYear()}</p>
              <p>Helping farmers grow healthy crops</p>
            </div>
          </Offcanvas.Body>
        </Offcanvas>

        {/* Main Content */}
        <div className="main-content">
          <Switch>
            <Route path="/home/" exact component={HomePage} />
            <Route path="/home/about" component={AboutPage} />
            <Route path="/home/predictions" component={PredictionPage} />
            <Redirect to="/home/" /> {/* Redirects to Home if no match */}
          </Switch>
        </div>

        {/* Logout Modal */}
        <Modal
          show={showModal}
          onHide={handleCloseModal}
          centered
          className="logout-modal"
        >
          <Modal.Header closeButton>
            <Modal.Title>Confirm Logout</Modal.Title>
          </Modal.Header>
          <Modal.Body>
            <div className="text-center mb-3">
              <FaSignOutAlt size={48} className="logout-icon" />
            </div>
            <p>
              Are you sure you want to log out of your Legume Doctor account?
            </p>
          </Modal.Body>
          <Modal.Footer>
            <Button
              variant="outline-secondary"
              onClick={handleCloseModal}
              className="btn-cancel"
            >
              Cancel
            </Button>
            <Button
              variant="danger"
              onClick={handleLogout}
              className="btn-logout"
            >
              Logout
            </Button>
          </Modal.Footer>
        </Modal>
      </Router>
    </div>
  );
};

export default MainMenuPage;
