// TC-03: the clear control empties the search and brings every task back
const PASSWORD = 'OldPassw0rd!x1'

// Precondition: the run registers its own user (registration signs in), then creates its own tasks.
const registerAndSignIn = (prefix: string) => {
  cy.visit('/')
  cy.findByRole('button', { name: 'Create account' }).click()
  cy.findByLabelText('Email').type(`${prefix}-${Date.now()}@example.com`)
  cy.findByLabelText('Password').type(PASSWORD, { log: false })
  cy.findByLabelText('Confirm password').type(PASSWORD, { log: false })
  cy.findByRole('button', { name: 'Create account' }).click()
  cy.findByRole('button', { name: 'Log out' }).should('be.visible')
}

const addTask = (title: string) => {
  cy.findByRole('button', { name: 'New task' }).click()
  cy.findByPlaceholderText('e.g. Design the login page').type(title)
  cy.findByRole('button', { name: 'Create task' }).click()
  cy.contains(title).should('be.visible')
}

describe('TC-03 clear control restores the full board', () => {
  it('empties the search, hides the clear control and shows all three tasks again', () => {
    // The board is one shared workspace, so the searched word is unique to this run.
    const word = `beta${Math.random().toString(36).slice(2, 10)}`
    const stamp = Date.now()
    const matching = `Task ${word}`
    const other1 = `Alpha ${stamp}`
    const other2 = `Gamma ${stamp}`
    registerAndSignIn('tc03')
    addTask(other1)
    addTask(matching)
    addTask(other2)

    // Given: the search input is empty and no clear control is shown
    cy.findByLabelText('Search tasks').should('have.value', '')
    cy.findByRole('button', { name: /clear/i }).should('not.exist')

    // When: I type the word and only the one matching task is shown
    cy.findByLabelText('Search tasks').type(word)
    cy.contains(matching).should('be.visible')
    cy.contains(other1).should('not.exist')
    cy.contains(other2).should('not.exist')

    // And: I click the clear control
    cy.findByRole('button', { name: /clear/i }).click()

    // Expected: input empty, clear control gone, all three tasks shown again
    cy.findByLabelText('Search tasks').should('have.value', '')
    cy.findByRole('button', { name: /clear/i }).should('not.exist')
    cy.contains(other1).should('be.visible')
    cy.contains(matching).should('be.visible')
    cy.contains(other2).should('be.visible')
  })
})
