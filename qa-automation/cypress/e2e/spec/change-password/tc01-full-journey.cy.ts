// TC-01: full journey — change, log out, old rejected, new accepted
const OLD = 'OldPassw0rd!x1'
const NEW = 'NewPassw0rd!y2'

// Precondition: the run registers its own user (registration signs in), then the test starts signed in.
const registerAndSignIn = (prefix: string) => {
  const email = `${prefix}-${Date.now()}@example.com`
  cy.visit('/')
  cy.findByRole('button', { name: 'Create account' }).click()
  cy.findByLabelText('Email').type(email)
  cy.findByLabelText('Password').type(OLD, { log: false })
  cy.findByLabelText('Confirm password').type(OLD, { log: false })
  cy.findByRole('button', { name: 'Create account' }).click()
  cy.findByRole('button', { name: 'Log out' }).should('be.visible')
  return email
}

const fillDialog = (current: string, next: string, confirm: string) => {
  cy.findByRole('button', { name: 'Change password' }).click()
  cy.findByRole('dialog').within(() => {
    cy.findByLabelText('Current password').type(current, { log: false })
    cy.findByLabelText('New password').type(next, { log: false })
    cy.findByLabelText('Confirm new password').type(confirm, { log: false })
  })
}

const toastOfType = (type: 'success' | 'error') =>
  cy.findByRole('region', { name: /notifications/i }).find(`[data-type="${type}"]`)

describe('TC-01 change password: full journey', () => {
  it('keeps the user signed in, rejects the old password and accepts the new one', () => {
    const email = registerAndSignIn('tc01')
    cy.findByRole('button', { name: 'Log out' }).click()

    // Step 1: sign in with OLD
    cy.findByLabelText('Email').type(email)
    cy.findByLabelText('Password').type(OLD, { log: false })
    cy.findByRole('button', { name: 'Sign in' }).click()
    cy.findByRole('button', { name: 'Log out' }).should('be.visible')

    // Steps 2-3: change OLD -> NEW, stay on the board
    fillDialog(OLD, NEW, NEW)
    cy.findByRole('dialog').within(() => cy.findByRole('button', { name: /change password|save|submit/i }).click())
    toastOfType('success').should('exist')
    cy.findByRole('dialog').should('not.exist')
    cy.findByRole('button', { name: 'Log out' }).should('be.visible')

    // Steps 4-6: log out, OLD is refused
    cy.findByRole('button', { name: 'Log out' }).click()
    cy.findByLabelText('Email').type(email)
    cy.findByLabelText('Password').type(OLD, { log: false })
    cy.findByRole('button', { name: 'Sign in' }).click()
    toastOfType('error').should('exist')
    cy.findByRole('button', { name: 'Sign in' }).should('be.visible')

    // Steps 7-8: NEW signs in
    cy.findByLabelText('Password').clear()
    cy.findByLabelText('Password').type(NEW, { log: false })
    cy.findByRole('button', { name: 'Sign in' }).click()
    cy.findByRole('button', { name: 'Log out' }).should('be.visible')
  })
})
