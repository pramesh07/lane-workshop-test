// TC-03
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

describe('TC-03 change password: double click', () => {
  it('sends one request and shows one success toast', () => {
    registerAndSignIn('tc03')
    // pass-through, only slowed so the in-flight window is long enough to observe
    cy.intercept('POST', '**/change-password', (req) => {
      req.on('response', (res) => res.setDelay(1500))
    }).as('change')

    fillDialog(OLD, NEW, NEW)
    cy.findByRole('dialog').within(() =>
      cy.findByRole('button', { name: /change password|save|submit/i }).dblclick(),
    )

    cy.findByRole('dialog').within(() =>
      cy.findByRole('button', { name: /change password|save|submit/i }).should('be.disabled'),
    )
    cy.wait('@change')
    toastOfType('success').should('have.length', 1)
    cy.findByRole('dialog').should('not.exist')
    cy.findByRole('button', { name: 'Log out' }).should('be.visible')
    cy.get('@change.all').should('have.length', 1)
  })
})
