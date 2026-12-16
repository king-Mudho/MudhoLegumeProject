describe('Legume Doctor', () => {
  it('redirects anonymous users to the login page', () => {
    cy.clearLocalStorage();
    cy.visit('/');
    cy.location('pathname').should('eq', '/login');
    cy.contains('button', /login/i).should('be.visible');
  });

  it('links from login to signup', () => {
    cy.visit('/login');
    cy.contains('a', /sign up/i).click();
    cy.location('pathname').should('eq', '/signup');
  });
});
