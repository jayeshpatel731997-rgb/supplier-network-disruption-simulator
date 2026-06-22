import { render, screen } from '@testing-library/react'

import { ResponsePanel } from './ResponsePanel'
import { gameTheory } from '../test/fixtures'

test('renders the strategic recommendation and all payoff outcomes', () => {
  render(<ResponsePanel result={gameTheory} />)

  expect(screen.getByText('ACT EARLY')).toBeInTheDocument()
  expect(screen.getByText('Our Buyer')).toBeInTheDocument()
  expect(screen.getByText('Competitor Buyers')).toBeInTheDocument()
  expect(screen.getAllByTestId('payoff-cell')).toHaveLength(4)
})

