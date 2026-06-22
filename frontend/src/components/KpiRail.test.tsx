import { render, screen } from '@testing-library/react'

import { KpiRail } from './KpiRail'
import { monteCarlo } from '../test/fixtures'

test('renders the requested risk KPIs with decision-friendly formatting', () => {
  render(<KpiRail result={monteCarlo} />)

  expect(screen.getByText('37%')).toBeInTheDocument()
  expect(screen.getByText('24.3')).toBeInTheDocument()
  expect(screen.getByText('41')).toBeInTheDocument()
  expect(screen.getByText('$2.84M')).toBeInTheDocument()
})

