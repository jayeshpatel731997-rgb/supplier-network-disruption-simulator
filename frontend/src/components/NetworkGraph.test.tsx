import { fireEvent, render, screen } from '@testing-library/react'
import { vi } from 'vitest'

import { NetworkGraph } from './NetworkGraph'
import { network } from '../test/fixtures'

test('lets a user select a supplier node', () => {
  const onSelect = vi.fn()
  render(<NetworkGraph network={network} selectedId="buyer" statuses={{ precision: 'disrupted' }} onSelect={onSelect} />)

  fireEvent.click(screen.getByRole('button', { name: /Precision Parts México/ }))

  expect(onSelect).toHaveBeenCalledWith('precision')
})

test('exposes disrupted status without relying on color alone', () => {
  render(<NetworkGraph network={network} selectedId="precision" statuses={{ precision: 'disrupted' }} onSelect={() => undefined} />)

  expect(screen.getByRole('button', { name: /Precision Parts México.*disrupted/i })).toHaveAttribute('aria-pressed', 'true')
})

