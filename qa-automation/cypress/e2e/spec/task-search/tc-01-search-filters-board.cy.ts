// TC-01: a search term filters the board (title or description, any letter case)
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

const addTask = (title: string, description: string) => {
  cy.findByRole('button', { name: 'New task' }).click()
  cy.findByPlaceholderText('e.g. Design the login page').type(title)
  if (description) cy.findByPlaceholderText('Add more details (optional)').type(description)
  cy.findByRole('button', { name: 'Create task' }).click()
  cy.contains(title).should('be.visible')
}

describe('TC-01 search term filters the board', () => {
  it('shows only the tasks containing the term, in title or description, ignoring case', () => {
    const word = `alpha${Date.now().toString(36)}`
    registerAndSignIn('tc01')
    addTask(`Title ${word} one`, '')
    addTask('Plain title two', `has ${word} in description`)
    addTask('Unrelated third', 'nothing here')

    cy.findByLabelText('Search tasks').type(word.toUpperCase())

    cy.contains('Unrelated third').should('not.exist')
    cy.contains(`Title ${word} one`).should('be.visible')
    cy.contains('Plain title two').should('be.visible')
    cy.findByRole('heading', { name: 'To Do' }).parent().should('contain.text', '2')
    cy.contains('2 tasks').should('be.visible')
  })
})
