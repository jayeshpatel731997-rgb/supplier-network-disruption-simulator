import { render, screen } from '@testing-library/react'

import { Timeline } from './Timeline'
import { cascade, network } from '../test/fixtures'

test('announces the buyer impact day', () => {
  render(<Timeline result={cascade} network={network} />)

  expect(screen.getByText(/Buyer impacted on day 12/i)).toBeInTheDocument()
})

test('shows day-by-day cascade events', () => {
  render(<Timeline result={cascade} network={network} />)

  expect(screen.getByText('Day 0')).toBeInTheDocument()
  expect(screen.getByText('Day 5')).toBeInTheDocument()
  expect(screen.getByText('Day 12')).toBeInTheDocument()
})

