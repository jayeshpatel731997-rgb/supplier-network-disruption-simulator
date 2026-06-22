import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, vi } from 'vitest'

import App from './App'
import * as api from './api'
import { cascade, gameTheory, monteCarlo, network, newsResult } from './test/fixtures'

vi.mock('./api')

beforeEach(() => {
  vi.mocked(api.getSampleNetwork).mockResolvedValue(network)
  vi.mocked(api.simulateCascade).mockResolvedValue(cascade)
  vi.mocked(api.runMonteCarlo).mockResolvedValue(monteCarlo)
  vi.mocked(api.getRecommendation).mockResolvedValue(gameTheory)
  vi.mocked(api.analyzeNews).mockResolvedValue(newsResult)
})

test('loads the sample supply network', async () => {
  render(<App />)

  expect(await screen.findByRole('button', { name: /Precision Parts México/ })).toBeInTheDocument()
  expect(screen.getByText('Supplier Network Disruption Simulator')).toBeInTheDocument()
})

test('marks the selected node disrupted and updates the decision surface', async () => {
  render(<App />)

  await userEvent.click(await screen.findByRole('button', { name: /Precision Parts México/ }))
  await userEvent.click(screen.getByRole('button', { name: /mark disrupted/i }))

  expect(api.simulateCascade).toHaveBeenCalledWith(network, 'precision')
  expect(await screen.findByText(/Buyer impacted on day 12/i)).toBeInTheDocument()
  expect(screen.getByText('ACT EARLY')).toBeInTheDocument()
})

test('keeps the simulation action disabled until a supplier is selected', async () => {
  render(<App />)

  expect(await screen.findByRole('button', { name: /mark disrupted/i })).toBeDisabled()
})
