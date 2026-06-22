import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { vi } from 'vitest'

import { NewsExtraction } from './NewsExtraction'
import { newsResult } from '../test/fixtures'

test('analyzes pasted news and clearly labels deterministic mock output', async () => {
  const analyze = vi.fn().mockResolvedValue(newsResult)
  render(<NewsExtraction analyze={analyze} />)

  const textbox = screen.getByRole('textbox', { name: /paste supplier news/i })
  await userEvent.clear(textbox)
  await userEvent.type(textbox, 'Cash flow pressure delayed shipments.')
  await userEvent.click(screen.getByRole('button', { name: /analyze news/i }))

  expect(analyze).toHaveBeenCalledWith('Cash flow pressure delayed shipments.')
  expect(await screen.findByText('Demo extraction')).toBeInTheDocument()
  expect(screen.getByText('Cash flow pressure reported')).toBeInTheDocument()
})
