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

// A column = its heading's grandparent row plus the cards below it (3 levels up from the <h2>).
const column = (name: string) => cy.findByRole('heading', { name }).parent().parent().parent()
const count = (name: string, n: number) =>
  cy.findByRole('heading', { name }).parent().parent().invoke('text').should('match', new RegExp(`^${name}\\s*${n}$`))

// Cards a column renders: ARIA-marked sortable items (no CSS classes).
const cards = (name: string) => column(name).find('[role="button"][aria-roledescription="sortable"]')
const expectColumn = (name: string, n: number) => {
  count(name, n)
  cards(name).should('have.length', n)
}

describe('TC-01 search term filters the board', () => {
  it('shows only the tasks containing the term, in title or description, ignoring case', () => {
    const word = `alpha${Date.now().toString(36)}`
    const titleMatch = `Title ${word} one`
    registerAndSignIn('tc01')
    addTask(titleMatch, '')
    addTask('Plain title two', `has ${word} in description`)
    addTask('Unrelated third', 'nothing here')
    column('To Do').should('contain.text', titleMatch).and('contain.text', 'Plain title two').and('contain.text', 'Unrelated third')

    cy.findByLabelText('Search tasks').type(word.toUpperCase())

    column('To Do').should('not.contain.text', 'Unrelated third')
    column('To Do').should('contain.text', titleMatch).and('contain.text', 'Plain title two')
    cy.contains('Unrelated third').should('not.exist')
    expectColumn('To Do', 2)
    expectColumn('In Progress', 0)
    expectColumn('In Review', 0)
    expectColumn('Done', 0)
  })
})
