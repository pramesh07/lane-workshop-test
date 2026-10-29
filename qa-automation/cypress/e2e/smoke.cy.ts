// Harness smoke: the frontend at BASE_URL loads and shows the signed-out entry point.
describe('smoke', () => {
  it('shows the sign-in form to a signed-out visitor', () => {
    cy.visit('/')
    cy.findByLabelText('Email').should('be.visible')
    cy.findByLabelText('Password').should('be.visible')
    cy.findByRole('button', { name: 'Sign in' }).should('be.visible')
  })
})
