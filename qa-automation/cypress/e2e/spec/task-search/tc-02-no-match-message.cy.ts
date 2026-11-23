// TC-02: a search term that matches no task shows the "no tasks match" message and no cards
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

// A column = its heading's grandparent row plus the cards below it (3 levels up from the <h2>).
const column = (name: string) => cy.findByRole('heading', { name }).parent().parent().parent()
// Cards a column renders: ARIA-marked sortable items (no CSS classes).
const cards = (name: string) => column(name).find('[role="button"][aria-roledescription="sortable"]')

describe('TC-02 no match shows the no-results message', () => {
  it('shows no task cards and the "no tasks match" message for a term in no task', () => {
    const stamp = Date.now()
    const first = `Alpha ${stamp}`
    const second = `Beta ${stamp}`
    const unmatched = `zq${Math.random().toString(36).slice(2, 10)}xj`
    registerAndSignIn('tc02')
    addTask(first)
    addTask(second)
    column('To Do').should('contain.text', first).and('contain.text', second)

    cy.findByLabelText('Search tasks').type(unmatched)

    cy.findByText(/no tasks match/i).should('be.visible')
    cards('To Do').should('have.length', 0)
    cards('In Progress').should('have.length', 0)
    cards('In Review').should('have.length', 0)
    cards('Done').should('have.length', 0)
    cy.contains(first).should('not.exist')
    cy.contains(second).should('not.exist')
  })
})
