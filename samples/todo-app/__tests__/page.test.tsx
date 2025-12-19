import '@testing-library/jest-dom'
import { render, screen, fireEvent } from '@testing-library/react'
import Home from '@/app/page'

// Mock localStorage
const localStorageMock = (() => {
  let store: Record<string, string> = {}

  return {
    getItem: (key: string) => store[key] || null,
    setItem: (key: string, value: string) => {
      store[key] = value.toString()
    },
    removeItem: (key: string) => {
      delete store[key]
    },
    clear: () => {
      store = {}
    }
  }
})()

Object.defineProperty(window, 'localStorage', {
  value: localStorageMock
})

describe('Todo App', () => {
  beforeEach(() => {
    localStorageMock.clear()
  })

  it('renders the todo app', () => {
    render(<Home />)
    expect(screen.getByText('Todo List')).toBeInTheDocument()
  })

  it('adds a new todo', () => {
    render(<Home />)
    const input = screen.getByPlaceholderText('What needs to be done?')
    const button = screen.getByText('Add')

    fireEvent.change(input, { target: { value: 'Test todo' } })
    fireEvent.click(button)

    expect(screen.getByText('Test todo')).toBeInTheDocument()
  })

  it('toggles todo completion', () => {
    render(<Home />)
    const input = screen.getByPlaceholderText('What needs to be done?')
    const button = screen.getByText('Add')

    fireEvent.change(input, { target: { value: 'Test todo' } })
    fireEvent.click(button)

    const checkbox = screen.getByRole('checkbox')
    fireEvent.click(checkbox)

    expect(checkbox).toBeChecked()
  })

  it('deletes a todo', () => {
    render(<Home />)
    const input = screen.getByPlaceholderText('What needs to be done?')
    const addButton = screen.getByText('Add')

    fireEvent.change(input, { target: { value: 'Test todo' } })
    fireEvent.click(addButton)

    const deleteButton = screen.getByText('Delete')
    fireEvent.click(deleteButton)

    expect(screen.queryByText('Test todo')).not.toBeInTheDocument()
  })

  it('filters todos by status', () => {
    render(<Home />)
    const input = screen.getByPlaceholderText('What needs to be done?')
    const addButton = screen.getByText('Add')

    // Add two todos
    fireEvent.change(input, { target: { value: 'Todo 1' } })
    fireEvent.click(addButton)
    fireEvent.change(input, { target: { value: 'Todo 2' } })
    fireEvent.click(addButton)

    // Complete first todo
    const checkboxes = screen.getAllByRole('checkbox')
    fireEvent.click(checkboxes[0])

    // Filter by active
    const activeButton = screen.getByText('Active')
    fireEvent.click(activeButton)

    expect(screen.getByText('Todo 2')).toBeInTheDocument()
    expect(screen.queryByText('Todo 1')).not.toBeInTheDocument()

    // Filter by completed
    const completedButton = screen.getByText('Completed')
    fireEvent.click(completedButton)

    expect(screen.getByText('Todo 1')).toBeInTheDocument()
    expect(screen.queryByText('Todo 2')).not.toBeInTheDocument()
  })
})
