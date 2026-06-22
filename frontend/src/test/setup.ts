import '@testing-library/jest-dom/vitest'
import { vi } from 'vitest'

class ResizeObserverMock {
  private callback: ResizeObserverCallback

  constructor(callback: ResizeObserverCallback) {
    this.callback = callback
  }

  observe(target: Element) {
    this.callback([
      {
        target,
        contentRect: { width: 800, height: 300, x: 0, y: 0, top: 0, right: 800, bottom: 300, left: 0, toJSON: () => ({}) },
        borderBoxSize: [],
        contentBoxSize: [],
        devicePixelContentBoxSize: [],
      },
    ], this as unknown as ResizeObserver)
  }
  unobserve() {}
  disconnect() {}
}

vi.stubGlobal('ResizeObserver', ResizeObserverMock)
vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(() => ({
  width: 800,
  height: 300,
  x: 0,
  y: 0,
  top: 0,
  right: 800,
  bottom: 300,
  left: 0,
  toJSON: () => ({}),
}))
