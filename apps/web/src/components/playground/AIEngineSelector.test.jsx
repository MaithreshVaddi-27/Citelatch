import { expect, it, vi } from 'vitest'
import { fireEvent, render, screen } from '@testing-library/react'
import { modelService } from '@/services/api'
import { AIEngineSelector } from './AIEngineSelector'

vi.mock('@/services/api', () => ({ modelService: { checkGemini: vi.fn() } }))

it('only checks the default Gemini model on request and reports a rejected key', async () => {
  modelService.checkGemini.mockRejectedValueOnce(new Error('Account disabled'))
  render(<AIEngineSelector selectedProvider="gemini" availableModels={[]}
    activeProviderInfo={{ configured: true, adapter_installed: true, default_model: 'test-model' }} />)
  expect(screen.getByText('Key configured')).toBeVisible()
  expect(modelService.checkGemini).not.toHaveBeenCalled()
  fireEvent.click(screen.getByRole('button', { name: 'Check Gemini access' }))
  expect(await screen.findByRole('alert')).toHaveTextContent('Account disabled')
  expect(modelService.checkGemini).toHaveBeenCalledTimes(1)
})
