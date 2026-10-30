// TC-02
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

describe('TC-02 change password: wrong current password', () => {
  it('shows an error, keeps the values and does not sign the user out', () => {
    const email = registerAndSignIn('tc02')
    const WRONG = 'WrongPass#999'

    fillDialog(WRONG, NEW, NEW)
    cy.findByRole('dialog').within(() => cy.findByRole('button', { name: /change password|save|submit/i }).click())

    toastOfType('error').should('exist')
    cy.findByRole('dialog').should('be.visible').within(() => {
      cy.findByLabelText('Current password').should('have.value', WRONG)
      cy.findByLabelText('New password').should('have.value', NEW)
      cy.findByLabelText('Confirm new password').should('have.value', NEW)
    })
    // the modal hides the board from the accessibility tree, so look for it with hidden: true
    cy.findByRole('button', { name: 'Log out', hidden: true }).should('exist')
    cy.findByRole('button', { name: 'Sign in', hidden: true }).should('not.exist')

    // OLD is still the password
    cy.findByRole('dialog').within(() => cy.findByRole('button', { name: /cancel/i }).click())
    cy.findByRole('button', { name: 'Log out' }).click()
    cy.findByLabelText('Email').type(email)
    cy.findByLabelText('Password').type(OLD, { log: false })
    cy.findByRole('button', { name: 'Sign in' }).click()
    cy.findByRole('button', { name: 'Log out' }).should('be.visible')
  })
})
